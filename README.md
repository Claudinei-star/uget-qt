# uGet Qt 1.0

**uGet Qt** é um port moderno e multiplataforma do clássico gerenciador de downloads **uGet**, reescrito com interface nativa em **Qt6 / QML** e alimentado pelo motor de alta velocidade **aria2**.

Projetado para integrar-se perfeitamente a ambientes desktop modernos (como **KDE Plasma**, **Deepin Desktop Environment** e **Windows 10/11**), o uGet Qt adapta automaticamente sua paleta de cores e translucidez ao tema claro ou escuro do sistema operacional.

---

## Principais Recursos

* **Interface Nativa Qt6 / QML com Efeito Translúcido:** Adapta-se dinamicamente ao esquema de cores do sistema (`SystemPalette`), eliminando problemas de contraste de fontes.
* **Motor aria2 Integrado (JSON-RPC):** Suporte a downloads acelerados com múltiplas conexões simultâneas (até 16 conexões por arquivo), pausa/retomada real e controle de banda.
* **Organização Inteligente por Categoria e Cabeçalho HTTP:** Identifica automaticamente a extensão real do arquivo (mesmo em URLs dinâmicas via `Content-Disposition`) e direciona para `Documents`, `Videos`, `Music`, `Pictures` ou `Downloads`.
* **Instância Única (IPC / `QLocalSocket`):** Impede a abertura de múltiplas janelas na barra de tarefas; links externos ou enviados pelos navegadores abrem apenas o **Pop-up de confirmação** sobre a janela ativa.
* **Integração Total com Navegadores:** Compatível com a extensão **uGet Integration** no **Google Chrome / Canary**, **Microsoft Edge** e **Mozilla Firefox** via `uget-integrator`.
* **Monitoramento de Área de Transferência & System Tray:** Captura opcional de links copiados (modo interativo ou silencioso) e minimização discreta na bandeja do sistema.

---

## Estrutura do Projeto

* `app.py` — Inicializador principal, controle de instância única (`QLocalSocket`) e ícone da bandeja (`QSystemTrayIcon`).
* `backend.py` — Comunicação JSON-RPC com o `aria2c`, detecção de categorias, cronômetro de download e persistência de configurações (`~/.config/uget-qt/config.json`).
* `model.py` — Modelo de dados reativo (`QAbstractListModel`) e contadores em tempo real por status e categoria.
* `main.qml` — Janela principal translúcida, menus completos, painel lateral, tabela de transferências e barra de status.
* `Dialogos.qml` — Janelas modais de *Novo Download*, *Configurações* e *Sobre*.

---

## Créditos e Direitos Autorais

* **Portado e Desenvolvido por:** Claudinei Pires Cruz
* **Criador do uGet Original:** C.H. Huang (黃正雄)
* **Gerente de Projeto do uGet Original:** Michael Tunnell ([visuex.com](https://visuex.com))

**Copyright:**
* `Copyright (C) 2026-2027 Claudinei Pires Cruz` (Versão Qt6 / QML)
* `Copyright (C) 2005-2020 C.H. Huang` (Projeto uGet Original)

Distribuído sob os termos da licença **GNU LGPL / GPL**.
