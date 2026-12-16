from PyQt6.QtQuick import QQuickWindow, QSGRendererInterface
import os
os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Fusion")
import sys, os, json, argparse, subprocess, shutil
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QMessageBox
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import Qt, QObject, pyqtSlot
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtNetwork import QLocalSocket
from model import DownloadModel
from backend import Aria2Backend
from i18n import Tradutor

def enviar_para_instancia_ativa(dados):
    sock = QLocalSocket()
    sock.connectToServer("uget_qt_ipc_socket")
    if sock.waitForConnected(400):
        sock.write(json.dumps(dados).encode("utf-8"))
        sock.waitForBytesWritten(400)
        sock.disconnectFromServer()
        return True
    return False

class ControladorApp(QObject):
    def __init__(self, app, janela):
        super().__init__()
        self.app = app
        self.janela = janela
        self.app.setQuitOnLastWindowClosed(False)

    @pyqtSlot()
    def alternarJanela(self):
        visivel = self.janela.isVisible() and self.janela.visibility() != 3
        if visivel:
            self.janela.hide()
        else:
            self.janela.show()
            self.janela.raise_()
            self.janela.requestActivate()

    @pyqtSlot()
    def confirmarSaida(self):
        resp = QMessageBox.question(
            None,
            "Confirmar Saída — uGet Qt",
            "Deseja realmente sair do uGet Qt?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if resp == QMessageBox.StandardButton.Yes:
            self.app.quit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--folder", default="")
    parser.add_argument("--filename", default="")
    parser.add_argument("--cookie", default="")
    parser.add_argument("--user-agent", dest="ua", default="")
    parser.add_argument("--minimized", action="store_true")
    parser.add_argument("urls", nargs="*")
    args, qt_args = parser.parse_known_args()

    url_inicial = next((u for u in args.urls if (u.startswith(("http://", "https://", "magnet:")) or u.lower().endswith(".torrent"))), "")

    if enviar_para_instancia_ativa({"url": url_inicial, "filename": args.filename, "folder": args.folder}):
        sys.exit(0)

    app = QApplication([sys.argv[0]] + qt_args)
    app.setApplicationName("uGet Qt")
    app.setDesktopFileName("uget-qt")
    icone = QIcon("/usr/share/icons/hicolor/scalable/apps/uget-icon.svg")
    app.setWindowIcon(icone)

    model = DownloadModel()
    backend = Aria2Backend(model, app.clipboard())
    tradutor = Tradutor()

    engine = QQmlApplicationEngine()
    tray_disponivel = QSystemTrayIcon.isSystemTrayAvailable()
    engine.rootContext().setContextProperty("downloadModel", model)
    engine.rootContext().setContextProperty("backend", backend)
    engine.rootContext().setContextProperty("i18n", tradutor)
    engine.rootContext().setContextProperty("trayAtivo", tray_disponivel)

    engine.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.qml"))
    if not engine.rootObjects():
        sys.exit(-1)

    janela = engine.rootObjects()[0]
    if args.minimized and tray_disponivel:
        janela.hide()
    ctrl = ControladorApp(app, janela)
    engine.rootContext().setContextProperty("ctrlApp", ctrl)

    if tray_disponivel:
        tray = QSystemTrayIcon(icone, app)
        tray.setToolTip("uGet Qt 1.0")
        menu_tray = QMenu()
        acao_abrir = QAction("Mostrar / Ocultar uGet Qt", app)
        acao_abrir.triggered.connect(ctrl.alternarJanela)
        acao_novo = QAction("Novo Download...", app)
        acao_novo.triggered.connect(lambda: (janela.show(), janela.raise_(), backend.abrirPopupLink.emit("", "", "Automático")))
        acao_sair = QAction("Sair", app)
        acao_sair.triggered.connect(ctrl.confirmarSaida)
        menu_tray.addAction(acao_abrir)
        menu_tray.addAction(acao_novo)
        menu_tray.addSeparator()
        menu_tray.addAction(acao_sair)
        tray.setContextMenu(menu_tray)
        tray.activated.connect(lambda reason: ctrl.alternarJanela() if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick) else None)
        tray.show()

        def exibir_notificacao(titulo, msg, is_erro):
            icone_msg = QSystemTrayIcon.MessageIcon.Critical if is_erro else QSystemTrayIcon.MessageIcon.Information
            tray.showMessage(titulo, msg, icone_msg, 5000)
            if os.name != "nt" and shutil.which("notify-send"):
                subprocess.Popen(["notify-send", "-a", "uGet Qt", "-i", "/usr/share/icons/hicolor/scalable/apps/uget-icon.svg", titulo, msg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        backend.notificarSistema.connect(exibir_notificacao)

    if url_inicial:
        cat, _ = backend.detectar_categoria(url_inicial, "Automático", args.filename)
        backend.abrirPopupLink.emit(url_inicial, args.filename, cat)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
