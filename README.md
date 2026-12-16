# uGet Qt 1.0

[![Download v1.0.0](https://img.shields.io/badge/Download-v1.0.0-2ea44f?style=for-the-badge&logo=github)](https://https://github.com/releases/latest)
[![Linux DEB](https://img.shields.io/badge/Linux-Debian%20%2F%20Deepin%20%2F%20KDE-A81D33?style=for-the-badge&logo=debian&logoColor=white)](https://https://github.com/releases/latest)
[![Windows x64](https://img.shields.io/badge/Windows-64--bit%20Portable-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://https://github.com/releases/latest)
[![Languages](https://img.shields.io/badge/Languages-18%20Idiomas-blueviolet?style=for-the-badge)](https://https://github.com/tree/main/locales)
[![License GPLv2+](https://img.shields.io/badge/License-GPL%20v2%2B-blue?style=for-the-badge)](https://https://github.com/blob/main/LICENSE)

---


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
