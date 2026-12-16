import os, pathlib

pasta = pathlib.Path("/home/Claudinei/Projetos/uget-qt")
pasta.mkdir(parents=True, exist_ok=True)

app_code = """import sys, os, json, subprocess, time, urllib.request, urllib.parse
from pathlib import Path
from PyQt6.QtCore import QObject, pyqtSlot, pyqtSignal, QTimer, QAbstractListModel, Qt, QModelIndex
from PyQt6.QtGui import QGuiApplication, QIcon
from PyQt6.QtQml import QQmlApplicationEngine

EXTENSOES = {
    "Documents": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".txt", ".rtf", ".csv", ".epub"},
    "Videos":    {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v"},
    "Music":     {".mp3", ".flac", ".wav", ".ogg", ".m4a", ".aac", ".wma"},
    "Pictures":  {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico", ".tiff"}
}

TODAS_EXTS = set().union(*EXTENSOES.values(), {".zip", ".rar", ".7z", ".tar", ".gz", ".xz", ".iso", ".deb", ".exe", ".msi", ".apk"})

class DownloadModel(QAbstractListModel):
    NameRole = Qt.ItemDataRole.UserRole + 1
    StatusRole = Qt.ItemDataRole.UserRole + 2
    ProgressRole = Qt.ItemDataRole.UserRole + 3
    SizeRole = Qt.ItemDataRole.UserRole + 4
    SpeedRole = Qt.ItemDataRole.UserRole + 5
    CategoryRole = Qt.ItemDataRole.UserRole + 6
    GidRole = Qt.ItemDataRole.UserRole + 7
    FolderRole = Qt.ItemDataRole.UserRole + 8

    def __init__(self):
        super().__init__()
        self._items = []

    def rowCount(self, parent=QModelIndex()):
        return len(self._items)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not (0 <= index.row() < len(self._items)):
            return None
        item = self._items[index.row()]
        roles = {
            self.NameRole: item["name"],
            self.StatusRole: item["status"],
            self.ProgressRole: item["progress"],
            self.SizeRole: item["size"],
            self.SpeedRole: item["speed"],
            self.CategoryRole: item["category"],
            self.GidRole: item["gid"],
            self.FolderRole: item["folder"],
        }
        return roles.get(role)

    def roleNames(self):
        return {
            self.NameRole: b"name",
            self.StatusRole: b"status",
            self.ProgressRole: b"progress",
            self.SizeRole: b"size",
            self.SpeedRole: b"speed",
            self.CategoryRole: b"category",
            self.GidRole: b"gid",
            self.FolderRole: b"folder",
        }

    def update_or_add(self, item):
        for i, existing in enumerate(self._items):
            if existing["gid"] == item["gid"]:
                self._items[i] = item
                idx = self.index(i)
                self.dataChanged.emit(idx, idx)
                return
        self.beginInsertRows(QModelIndex(), 0, 0)
        self._items.insert(0, item)
        self.endInsertRows()

    def clear_all(self):
        self.beginResetModel()
        self._items.clear()
        self.endResetModel()

class Aria2Backend(QObject):
    linkDetectado = pyqtSignal(str)
    configCarregada = pyqtSignal(int, int, str, bool)

    def __init__(self, model, clipboard):
        super().__init__()
        self.model = model
        self.clipboard = clipboard
        self.ultimo_clip = ""
        host = "http://" + "127.0.0.1"
        self.rpc_url = host + ":6800/jsonrpc"
        self.base_home = str(Path.home())
        self.config_dir = os.path.join(self.base_home, ".config", "uget-qt")
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.config = self.load_config()
        self.start_aria2()

        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_status)
        self.timer.start(1000)

        self.clip_timer = QTimer()
        self.clip_timer.timeout.connect(self.check_clipboard)
        self.clip_timer.start(1200)

    def load_config(self):
        os.makedirs(self.config_dir, exist_ok=True)
        padrao = {"conexoes": 8, "simultaneos": 3, "limite_velocidade": "0", "monitorar_clipboard": False}
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    padrao.update(json.load(f))
            except Exception:
                pass
        return padrao

    @pyqtSlot()
    def solicitarConfig(self):
        self.configCarregada.emit(
            int(self.config.get("conexoes", 8)),
            int(self.config.get("simultaneos", 3)),
            str(self.config.get("limite_velocidade", "0")),
            bool(self.config.get("monitorar_clipboard", False))
        )

    @pyqtSlot(int, int, str, bool)
    def salvarConfig(self, conexoes, simultaneos, limite, monitorar):
        self.config = {
            "conexoes": conexoes,
            "simultaneos": simultaneos,
            "limite_velocidade": limite.strip() or "0",
            "monitorar_clipboard": monitorar
        }
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2)
        self.rpc_call("aria2.changeGlobalOption", [{
            "max-concurrent-downloads": str(simultaneos),
            "max-overall-download-limit": self.config["limite_velocidade"]
        }])

    @pyqtSlot(bool)
    def setMonitorarClipboard(self, ativo):
        self.config["monitorar_clipboard"] = ativo
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2)

    def check_clipboard(self):
        if not self.config.get("monitorar_clipboard", False):
            return
        texto = self.clipboard.text().strip()
        if texto and texto != self.ultimo_clip and (texto.startswith("http://") or texto.startswith("https://")):
            self.ultimo_clip = texto
            ext = os.path.splitext(urllib.parse.urlparse(texto).path)[1].lower()
            if ext in TODAS_EXTS:
                self.linkDetectado.emit(texto)

    def start_aria2(self):
        if self.rpc_call("aria2.getVersion") is None:
            subprocess.Popen([
                "aria2c", "--enable-rpc", "--rpc-listen-all=false",
                "--rpc-listen-port=6800", "--continue=true",
                f"--max-connection-per-server={self.config[
