# Guia de Instalação e Portabilidade — uGet Qt 1.0

## 1. Instalação no Linux (Debian, Deepin 25, KDE Plasma / Kubuntu)

### Pré-requisitos
Instale o Python 3, os módulos Qt6/QML e o motor `aria2`:

```bash
sudo apt update
sudo apt install -y aria2 python3-pyqt6 python3-pyqt6.qtquick qml6-module-qtquick qml6-module-qtquick-controls qml6-module-qtquick-layouts
```

### Instalação na Raiz (`/opt/uget-qt`)
```bash
sudo mkdir -p /opt/uget-qt
sudo cp app.py backend.py model.py main.qml Dialogos.qml /opt/uget-qt/

sudo printf "#!/bin/bash\nexport QT_QUICK_CONTROLS_STYLE=Fusion\nexec python3 /opt/uget-qt/app.py \"\\$@\"\n" > /usr/local/bin/uget-qt
sudo chmod +x /usr/local/bin/uget-qt
```

### Integração com Navegadores (Chrome, Edge e Firefox)
1. Instale o pacote `uget-integrator` no sistema e a extensão **uGet Integration** no seu navegador.
2. Crie o redirecionamento para o uGet Qt:
   ```bash
   sudo ln -sf /usr/local/bin/uget-qt /usr/local/bin/uget-gtk
   ```
3. Para o **Mozilla Firefox**, copie o manifesto Native Messaging:
   ```bash
   sudo mkdir -p /usr/lib/mozilla/native-messaging-hosts
   sudo cp /etc/chromium/native-messaging-hosts/com.ugetdm.ugetintegrator.json /usr/lib/mozilla/native-messaging-hosts/
   ```

---

## 2. Portabilidade para Windows 10 / 11

Como o **uGet Qt 1.0** foi desenvolvido em **Python + PyQt6 + QML**, o mesmo código-fonte roda nativamente no Windows sem alterações na interface.

### Passos para Executar ou Gerar Executável (`.exe`) no Windows
1. **Instale o Python 3.11+ (64 bits)** no Windows marcando a opção *Add Python to PATH*.
2. **Instale o PyQt6** via PowerShell ou Prompt de Comando:
   ```powershell
   pip install PyQt6 pyinstaller
   ```
3. **Adicione o `aria2c.exe`:** Baixe o binário oficial do `aria2` para Windows (`aria2-*-win-64bit-build1.zip`) e coloque o `aria2c.exe` na mesma pasta do `app.py` (ou em uma pasta incluída no `PATH` do Windows).
4. **Substitua `xdg-open` no Windows (Opcional):** Na função `abrirPasta` do `backend.py`, utilize `os.startfile(pasta)` quando `os.name == "nt"`.
5. **Gerar Executável Único (`uGet-Qt.exe`):**
   ```powershell
   pyinstaller --noconfirm --onefile --windowed --name "uGet-Qt" --add-data "main.qml;." --add-data "Dialogos.qml;." app.py
   ```
   O executável final será gerado na pasta `dist/uGet-Qt.exe`, pronto para ser distribuído ou incluído em instaladores (Inno Setup / NSIS).
