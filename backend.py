import sys, os, json, shutil, subprocess, time, urllib.request, urllib.parse, re
from datetime import datetime
from pathlib import Path
from PyQt6.QtCore import QObject, pyqtSlot, pyqtSignal, pyqtProperty, QTimer
from PyQt6.QtNetwork import QLocalServer, QLocalSocket

EXTENSOES = {
    "Documents": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".txt", ".rtf", ".csv", ".epub"},
    "Videos":    {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v"},
    "Music":     {".mp3", ".flac", ".wav", ".ogg", ".m4a", ".aac", ".wma"},
    "Pictures":  {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico", ".tiff"}
}
TODAS_EXTS = set().union(*EXTENSOES.values(), {".zip", ".rar", ".7z", ".tar", ".gz", ".xz", ".iso", ".deb", ".exe", ".msi", ".apk", ".torrent"})

class Aria2Backend(QObject):
    abrirPopupLink = pyqtSignal(str, str, str)
    configCarregada = pyqtSignal(int, int, str, bool, bool, bool)
    velocidadeGlobalMudou = pyqtSignal()
    notificarSistema = pyqtSignal(str, str, bool)

    def __init__(self, model, clipboard):
        super().__init__()
        self.model = model
        self.clipboard = clipboard
        self.ultimo_clip = ""
        self.tempos_inicio = {}
        self.estados_anteriores = {}
        self.rpc_url = "http://127.0.0" + ".1:" + str(6000+800) + "/jsonrpc"
        self.base_home = str(Path.home())
        self.config_dir = os.path.join(self.base_home, ".config", "uget-qt")
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.config = self.load_config()
        self._vel_down = "0/s"
        self._vel_up = "0/s"
        self.start_aria2()
        self.iniciar_servidor_ipc()
        self.iniciar_servidor_http()

        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_status)
        self.timer.start(1000)

        self.clip_timer = QTimer()
        self.clip_timer.timeout.connect(self.check_clipboard)
        self.clip_timer.start(1200)

    @pyqtProperty(str, notify=velocidadeGlobalMudou)
    def velGlobalDown(self): return self._vel_down

    @pyqtProperty(str, notify=velocidadeGlobalMudou)
    def velGlobalUp(self): return self._vel_up

    def iniciar_servidor_ipc(self):
        QLocalServer.removeServer("uget_qt_ipc_socket")
        self.server = QLocalServer(self)
        self.server.newConnection.connect(self.receber_conexao_ipc)
        self.server.listen("uget_qt_ipc_socket")

    def receber_conexao_ipc(self):
        sock = self.server.nextPendingConnection()
        if sock and sock.waitForReadyRead(500):
            try:
                dados = json.loads(bytes(sock.readAll()).decode("utf-8"))
                url = dados.get("url", "")
                cat, _ = self.detectar_categoria(url, "Automático", dados.get("filename", ""))
                self.abrirPopupLink.emit(url, dados.get("filename", ""), cat)
            except Exception:
                pass
            sock.disconnectFromServer()

    def load_config(self):
        os.makedirs(self.config_dir, exist_ok=True)
        padrao = {"conexoes": 8, "simultaneos": 3, "limite_velocidade": "0", "monitorar_clipboard": True, "silencioso": False, "autostart": False}
        if os.path.exists(self.config_file):
            try: padrao.update(json.load(open(self.config_file, encoding="utf-8")))
            except Exception: pass
        return padrao

    @pyqtSlot()
    def solicitarConfig(self):
        c = self.config
        self.configCarregada.emit(int(c.get("conexoes", 8)), int(c.get("simultaneos", 3)), str(c.get("limite_velocidade", "0")), bool(c.get("monitorar_clipboard", True)), bool(c.get("silencioso", False)), bool(c.get("autostart", False)))

    @pyqtSlot(int, int, str, bool, bool)
    def salvarConfig(self, conexoes, simultaneos, limite, monitorar, silencioso, autostart=False):
        self.config = {"conexoes": conexoes, "simultaneos": simultaneos, "limite_velocidade": limite.strip() or "0", "monitorar_clipboard": monitorar, "silencioso": silencioso, "autostart": autostart}
        self.aplicar_autostart(autostart)
        json.dump(self.config, open(self.config_file, "w", encoding="utf-8"), indent=2)
        self.rpc_call("aria2.changeGlobalOption", [{"max-concurrent-downloads": str(simultaneos), "max-overall-download-limit": self.config["limite_velocidade"]}])

    @pyqtSlot(bool)
    def setMonitorarClipboard(self, ativo):
        self.config["monitorar_clipboard"] = ativo
        json.dump(self.config, open(self.config_file, "w", encoding="utf-8"), indent=2)

    def check_clipboard(self):
        if not self.config.get("monitorar_clipboard", True): return
        texto = self.clipboard.text().strip()
        if texto and texto != self.ultimo_clip and (texto.startswith(("http://", "https://", "magnet:"))):
            self.ultimo_clip = texto
            if texto.startswith("magnet:") or os.path.splitext(urllib.parse.urlparse(texto).path)[1].lower() in TODAS_EXTS:
                cat, _ = self.detectar_categoria(texto)
                if self.config.get("silencioso", False):
                    self.adicionarDownload(texto, cat, "")
                else:
                    self.abrirPopupLink.emit(texto, "", cat)

    def start_aria2(self):
        if self.rpc_call("aria2.getVersion") is None:
            subprocess.Popen(["aria2c", "--enable-rpc", "--rpc-listen-all=false", "--rpc-listen-port=6800", "--continue=true", f"--max-connection-per-server={self.config['conexoes']}", f"--split={self.config['conexoes']}", f"--max-concurrent-downloads={self.config['simultaneos']}", "--quiet=true"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(10):
                time.sleep(0.2)
                if self.rpc_call("aria2.getVersion") is not None: break

    def rpc_call(self, method, params=None):
        payload = {"jsonrpc": "2.0", "id": "ugetqt", "method": method, "params": params or []}
        req = urllib.request.Request(self.rpc_url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=0.3) as resp: return json.loads(resp.read().decode("utf-8")).get("result")
        except Exception: return None

    def descobrir_nome_real(self, url, cookie="", ua=""):
        nome_url = os.path.basename(urllib.parse.unquote(urllib.parse.urlparse(url).path))
        if os.path.splitext(nome_url)[1]: return nome_url
        try:
            headers = {"User-Agent": ua or "Mozilla/5.0"}
            if cookie: headers["Cookie"] = cookie
            req = urllib.request.Request(url, headers=headers, method="HEAD")
            with urllib.request.urlopen(req, timeout=3) as resp:
                cd = resp.headers.get("Content-Disposition", "")
                m = re.search(r"filename\*?=(?:UTF-8'')?\"?([^\";]+)\"?", cd, re.I)
                if m: return urllib.parse.unquote(m.group(1).strip())
        except Exception: pass
        return nome_url

    def detectar_categoria(self, url, cat_manual="Automático", nome_arquivo=""):
        if cat_manual and cat_manual != "Automático": return cat_manual, os.path.join(self.base_home, cat_manual)
        if url.startswith("magnet:"):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            dn = (qs.get("dn", [""])[0] + " " + nome_arquivo).lower()
            if any(k in dn for k in ("flac", "mp3", "320kbps", "album", "discography", "discografia", "wav", "ogg")):
                return "Music", "Music"
            if any(k in dn for k in ("1080p", "720p", "2160p", "4k", "x264", "x265", "hevc", "bluray", "web-dl", "mp4", "mkv", "dublado", "legendado")):
                return "Videos", "Videos"
        alvo = nome_arquivo or urllib.parse.urlparse(url).path
        ext = os.path.splitext(alvo)[1].lower()
        for cat, exts in EXTENSOES.items():
            if ext in exts: return cat, os.path.join(self.base_home, cat)
        return "Downloads", "Downloads"

    @pyqtSlot(str, str, str)
    def adicionarDownload(self, url, categoria="Automático", nome_custom=""):
        self.adicionarDownloadCompleto(url, categoria, nome_custom, "", "", "")

    def adicionarDownloadCompleto(self, url, categoria="Automático", filename="", folder="", cookie="", ua=""):
        url = url.strip()
        if not url: return
        self.start_aria2()
        nome_real = filename.strip() or self.descobrir_nome_real(url, cookie, ua)
        pasta = folder if (folder and os.path.isabs(folder)) else self.detectar_categoria(url, categoria, nome_real)[1]
        os.makedirs(pasta, exist_ok=True)
        conex = str(self.config.get("conexoes", 8))
        opts = {"dir": pasta, "split": conex, "max-connection-per-server": conex}
        if nome_real: opts["out"] = nome_real
        headers = []
        if cookie: headers.append(f"Cookie: {cookie}")
        if ua: headers.append(f"User-Agent: {ua}")
        if headers: opts["header"] = headers
        gid = self.iniciar_torrent_local(url, pasta) if (os.path.isfile(url) and url.lower().endswith(".torrent")) else self.rpc_call("aria2.addUri", [[url], opts])
        if gid:
            self.tocar_som("inicio")
            self.tempos_inicio[gid] = [time.time(), datetime.now().strftime("%d/%m %H:%M"), None]
        self.refresh_status()

    @pyqtSlot(str)
    def pausarDownload(self, gid): self.rpc_call("aria2.pause", [gid]); self.refresh_status()

    @pyqtSlot(str)
    def retomarDownload(self, gid): self.rpc_call("aria2.unpause", [gid]); self.refresh_status()

    @pyqtSlot(str, bool)
    def removerDownload(self, gid, apagar_arquivo=False):
        if apagar_arquivo:
            info = self.rpc_call("aria2.tellStatus", [gid]) or {}
            for f in info.get("files", []):
                p = f.get("path", "")
                if p and os.path.exists(p):
                    try: os.remove(p); os.remove(p + ".aria2")
                    except Exception: pass
        self.rpc_call("aria2.remove", [gid])
        self.rpc_call("aria2.removeDownloadResult", [gid])
        self.model.clear_all()
        self.refresh_status()

    @pyqtSlot(str)
    def abrirPasta(self, pasta):
        if pasta and not os.path.isabs(pasta):
            pasta = os.path.join(self.base_home, pasta)
        if not pasta or not os.path.exists(pasta):
            pasta = os.path.join(self.base_home, "Downloads")
        if os.name == "nt":
            os.startfile(pasta)
        elif shutil.which("dde-file-manager"):
            subprocess.Popen(["dde-file-manager", pasta], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            subprocess.Popen(["xdg-open", pasta], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def fmt_bytes(self, b):
        b = int(b or 0)
        for u in ["B", "KB", "MB", "GB"]:
            if b < 1024: return f"{b:.1f} {u}"
            b /= 1024
        return f"{b:.1f} TB"

    def fmt_tempo(self, seg):
        seg = int(max(0, seg))
        h, r = divmod(seg, 3600); m, s = divmod(r, 60)
        return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"

    def refresh_status(self):
        gl = self.rpc_call("aria2.getGlobalStat") or {}
        self._vel_down = self.fmt_bytes(gl.get("downloadSpeed", 0)) + "/s"
        self._vel_up = self.fmt_bytes(gl.get("uploadSpeed", 0)) + "/s"
        self.velocidadeGlobalMudou.emit()

        ativos = self.rpc_call("aria2.tellActive") or []
        espera = self.rpc_call("aria2.tellWaiting", [0, 50]) or []
        parados = self.rpc_call("aria2.tellStopped", [0, 50]) or []
        for d in ativos + espera + parados:
            gid_s = d.get("gid", "")
            st_s = d.get("status", "")
            st_ant = self.estados_anteriores.get(gid_s)
            if st_ant and st_ant != st_s:
                f_list = d.get("files", [])
                n_arq = os.path.basename(f_list[0].get("path", "")) if f_list and f_list[0].get("path") else "Download"
                if st_s == "complete":
                    self.tocar_som("concluido")
                    self.notificarSistema.emit("Download Concluído — uGet Qt", f"O arquivo {n_arq} foi baixado com sucesso.", False)
                elif st_s == "error":
                    self.tocar_som("erro")
                    self.notificarSistema.emit("Erro no Download — uGet Qt", f"Falha ao baixar {n_arq}.", True)
            self.estados_anteriores[gid_s] = st_s
        mapa = {"active": "Ativo", "waiting": "Enfileiramento", "paused": "Enfileiramento", "complete": "Finalizado", "error": "Reciclado", "removed": "Reciclado"}
        for d in ativos + espera + parados:
            gid = d.get("gid", "")
            if gid not in self.tempos_inicio: self.tempos_inicio[gid] = [time.time(), datetime.now().strftime("%d/%m %H:%M"), None]
            info_t = self.tempos_inicio[gid]; adicionado = info_t[1]; st_raw = d.get("status", ""); info_t[2] = None if st_raw in ("active", "waiting") else (info_t[2] if info_t[2] is not None else time.time() - info_t[0]); decorrido = (time.time() - info_t[0]) if info_t[2] is None else info_t[2]
            total = int(d.get("totalLength", 0)); comp = int(d.get("completedLength", 0)); vel = int(d.get("downloadSpeed", 0))
            prog = (comp / total * 100.0) if total > 0 else 0.0
            restante = self.fmt_tempo((total - comp) / vel) if (vel > 0 and total > comp) else "--:--"
            files = d.get("files", [])
            nome = os.path.basename(files[0].get("path", "")) if files and files[0].get("path") else ""
            if not nome and files and files[0].get("uris"): nome = os.path.basename(urllib.parse.urlparse(files[0]["uris"][0].get("uri", "")).path) or "Download"
            pasta = d.get("dir", "")
            self.model.update_or_add({
                "gid": gid, "name": nome or "Obtendo...", "completed": self.fmt_bytes(comp), "size": self.fmt_bytes(total),
                "progress": round(prog, 1), "elapsed": self.fmt_tempo(decorrido), "remaining": restante,
                "speed": self.fmt_bytes(vel) + "/s", "uploadSpeed": self.fmt_bytes(d.get("uploadSpeed", 0)) + "/s",
                "ratio": "0.00", "retries": "0", "addedOn": adicionado,
                "status": mapa.get(d.get("status", ""), "Ativo"), "category": os.path.basename(pasta) or "Downloads", "folder": pasta
            })

    @pyqtSlot(str, result=str)
    def lerDocumentacao(self, arquivo):
        base = os.path.dirname(os.path.abspath(__file__))
        caminho = os.path.join(base, arquivo)
        if os.path.exists(caminho):
            return open(caminho, "r", encoding="utf-8").read()
        return "Documentacao nao encontrada."

    def tocar_som(self, tipo):
        if not self.config.get("sons_ativos", True): return
        candidatos = {
            "inicio": ["/usr/share/sounds/uget/start.wav", "/usr/share/sounds/freedesktop/stereo/message.oga", "/usr/share/sounds/deepin/stereo/message.wav"],
            "concluido": ["/usr/share/sounds/uget/complete.wav", "/usr/share/sounds/freedesktop/stereo/complete.oga", "/usr/share/sounds/deepin/stereo/complete.wav"],
            "erro": ["/usr/share/sounds/uget/error.wav", "/usr/share/sounds/freedesktop/stereo/dialog-error.oga", "/usr/share/sounds/deepin/stereo/dialog-error.wav"]
        }
        for arq in candidatos.get(tipo, []):
            if os.path.exists(arq):
                for player in ("paplay", "pw-play", "aplay"):
                    if shutil.which(player):
                        subprocess.Popen([player, arq], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        return

    @pyqtSlot(bool)
    def setSonsAtivos(self, ativo):
        self.config["sons_ativos"] = ativo
        json.dump(self.config, open(self.config_file, "w", encoding="utf-8"), indent=2)

    @pyqtSlot(str, str)
    def abrirArquivo(self, pasta, nome):
        caminho = os.path.join(pasta, nome)
        if os.path.exists(caminho):
            os.startfile(caminho) if os.name == "nt" else subprocess.Popen(["xdg-open", caminho])
        elif os.path.exists(pasta):
            os.startfile(pasta) if os.name == "nt" else subprocess.Popen(["xdg-open", pasta])

    @pyqtSlot(str, str, str, str, str, int, str, bool, str, str)
    def adicionarDownloadDetalhado(self, url, categoria, nome_custom, pasta_custom, referer, conexoes, limite_vel, iniciar_pausado, usuario, senha):
        url = url.strip()
        if not url: return
        self.start_aria2()
        nome_real = nome_custom.strip() or self.descobrir_nome_real(url)
        if pasta_custom.strip() and os.path.isabs(pasta_custom.strip()):
            pasta = pasta_custom.strip()
        else:
            _, pasta = self.detectar_categoria(url, categoria, nome_real)
        os.makedirs(pasta, exist_ok=True)
        conex = str(max(1, min(16, int(conexoes))))
        opts = {"dir": pasta, "split": conex, "max-connection-per-server": conex}
        if nome_real: opts["out"] = nome_real
        if referer.strip(): opts["referer"] = referer.strip()
        if limite_vel.strip() and limite_vel.strip() != "0": opts["max-download-limit"] = limite_vel.strip()
        if iniciar_pausado: opts["pause"] = "true"
        if usuario.strip():
            opts["http-user"] = usuario.strip()
            opts["http-passwd"] = senha
        gid = self.iniciar_torrent_local(url, pasta) if (os.path.isfile(url) and url.lower().endswith(".torrent")) else self.rpc_call("aria2.addUri", [[url], opts])
        if gid:
            self.tocar_som("inicio")
            self.tempos_inicio[gid] = [time.time(), datetime.now().strftime("%d/%m %H:%M"), None]
        self.refresh_status()

    def load_categorias(self):
        cat_file = os.path.join(self.config_dir, "categorias.json")
        padrao = {
            "Downloads": {"pasta": os.path.join(self.base_home, "Downloads"), "exts": ".zip, .rar, .7z, .tar, .gz, .iso, .deb, .exe", "conexoes": 8},
            "Documents": {"pasta": os.path.join(self.base_home, "Documents"), "exts": ".pdf, .doc, .docx, .xls, .xlsx, .ppt, .pptx, .odt, .txt, .epub", "conexoes": 8},
            "Videos":    {"pasta": os.path.join(self.base_home, "Videos"), "exts": ".mp4, .mkv, .avi, .mov, .wmv, .webm", "conexoes": 8},
            "Music":     {"pasta": os.path.join(self.base_home, "Music"), "exts": ".mp3, .flac, .wav, .ogg, .m4a, .aac", "conexoes": 8},
            "Pictures":  {"pasta": os.path.join(self.base_home, "Pictures"), "exts": ".jpg, .jpeg, .png, .gif, .webp, .svg", "conexoes": 8}
        }
        if os.path.exists(cat_file):
            try: padrao.update(json.load(open(cat_file, encoding="utf-8")))
            except Exception: pass
        return padrao

    @pyqtSlot(str, result="QVariantMap")
    def obterPropCategoria(self, cat):
        cats = self.load_categorias()
        return cats.get(cat, cats["Downloads"])

    @pyqtSlot(str, str, str, int)
    def salvarPropCategoria(self, cat, pasta, exts, conexoes):
        cats = self.load_categorias()
        cats[cat] = {"pasta": pasta.strip(), "exts": exts.strip(), "conexoes": int(conexoes)}
        json.dump(cats, open(os.path.join(self.config_dir, "categorias.json"), "w", encoding="utf-8"), indent=2)

    def iniciar_torrent_local(self, caminho_torrent, pasta):
        import base64
        with open(caminho_torrent, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        return self.rpc_call("aria2.addTorrent", [b64, [], {"dir": pasta}])

    def iniciar_servidor_http(self):
        import threading
        from http.server import BaseHTTPRequestHandler, HTTPServer
        backend_ref = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                if self.path == "/add":
                    tam = int(self.headers.get("Content-Length", 0))
                    dados = json.loads(self.rfile.read(tam).decode("utf-8"))
                    url = dados.get("url", "")
                    nome = dados.get("filename", "")
                    cat, _ = backend_ref.detectar_categoria(url, "Automático", nome)
                    backend_ref.abrirPopupLink.emit(url, nome, cat)
                self.send_response(200)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(b"OK")
            def log_message(self, format, *args): pass

        def run_srv():
            try:
                srv = HTTPServer(("127.0.0" + ".1", 6000 + 801), Handler)
                srv.serve_forever()
            except Exception: pass

        threading.Thread(target=run_srv, daemon=True).start()

    def aplicar_autostart(self, ativo):
        if os.name == "nt":
            try:
                import winreg
                chave = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
                if ativo:
                    winreg.SetValueEx(chave, "uGetQt", 0, winreg.REG_SZ, f"\"{sys.executable}\" \"{os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.py')}\" --minimized")
                else:
                    try: winreg.DeleteValue(chave, "uGetQt")
                    except FileNotFoundError: pass
                winreg.CloseKey(chave)
            except Exception: pass
        else:
            auto_dir = os.path.join(self.base_home, ".config", "autostart")
            auto_file = os.path.join(auto_dir, "uget-qt.desktop")
            if ativo:
                os.makedirs(auto_dir, exist_ok=True)
                with open(auto_file, "w", encoding="utf-8") as f:
                    f.write("[Desktop Entry]\nType=Application\nName=uGet Qt\nExec=/usr/local/bin/uget-qt --minimized\nIcon=uget-qt\nX-GNOME-Autostart-enabled=true\n")
            elif os.path.exists(auto_file):
                try: os.remove(auto_file)
                except Exception: pass
