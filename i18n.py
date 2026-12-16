import os, json, locale
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, pyqtSlot

class Tradutor(QObject):
    idiomaMudou = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.loc_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locales")
        self.textos = {}
        self.carregar_todos()
        sys_lang = (locale.getdefaultlocale()[0] or "pt")[:2].lower()
        self._lang = sys_lang if sys_lang in self.textos else ("en" if "en" in self.textos else "pt")

    def carregar_todos(self):
        if os.path.isdir(self.loc_dir):
            for arq in sorted(os.listdir(self.loc_dir)):
                if arq.endswith(".json"):
                    cod = arq[:-5]
                    try:
                        self.textos[cod] = json.load(open(os.path.join(self.loc_dir, arq), encoding="utf-8"))
                    except Exception:
                        pass

    @pyqtProperty("QVariantMap", notify=idiomaMudou)
    def t(self):
        base = dict(self.textos.get("en", {}))
        base.update(self.textos.get(self._lang, {}))
        return base

    @pyqtProperty("QVariantList", notify=idiomaMudou)
    def disponiveis(self):
        return [{"codigo": k, "nome": v.get("nome_idioma", k)} for k, v in self.textos.items()]

    @pyqtProperty(str, notify=idiomaMudou)
    def atual(self): return self._lang

    @pyqtSlot(str)
    def mudarIdioma(self, codigo):
        if codigo in self.textos and codigo != self._lang:
            self._lang = codigo
            self.idiomaMudou.emit()
