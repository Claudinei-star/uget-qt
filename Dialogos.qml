import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: rootDialogos
    property string catEditando: "Downloads"

    function abrirNovo(url, nome, cat) {
        campoUrl.text = url || ""
        campoNome.text = nome || ""
        var catFinal = cat || "Automático"
        listaCatPopup.currentIndex = Math.max(0, listaCatPopup.model.indexOf(catFinal))
        atualizarPastaPreview(catFinal)
        campoReferer.clear()
        campoUser.clear()
        campoPass.clear()
        radioExecutavel.checked = true
        barAbasNovo.currentIndex = 0
        dialogoNovo.open()
    }

    function atualizarPastaPreview(cat) {
        if (cat === "Automático") campoPasta.text = "Pasta Automática (Downloads / Videos / Music...)"
        else campoPasta.text = backend.obterPropCategoria(cat).pasta
    }

    function abrirPropCat(cat) { var alvo = (cat && cat !== "Todas") ? cat : "Downloads"; var p = backend.obterPropCategoria(alvo); catEditando = alvo; campoPastaCat.text = p.pasta; campoExtsCat.text = p.exts; spinConexCat.value = p.conexoes; dialogoPropCat.open() }
    function abrirConfig() { backend.solicitarConfig(); dialogoConfig.open() }
    function abrirDoc() { textoDoc.text = backend.lerDocumentacao("README.md"); dialogoDoc.open() }
    function abrirSobre() { dialogoSobre.open() }

    Connections {
        target: backend
        function onConfigCarregada(c, s, l, m, sil, auto) { checkAutostart.checked = auto;
            spinConexoes.value = c; spinConexoesPopup.value = c
            spinSimultaneos.value = s; campoLimite.text = l
            checkClipboard.checked = m; checkSilencioso.checked = sil
        }
    }

    Dialog {
        id: dialogoNovo
        title: "Novo Download — uGet Qt"
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel
        anchors.centerIn: Overlay.overlay
        width: 720
        height: 440

        RowLayout {
            anchors.fill: parent
            spacing: 10

            Rectangle {
                Layout.preferredWidth: 165
                Layout.fillHeight: true
                color: "transparent"
                border.color: palette.mid
                border.width: 1

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 4
                    spacing: 2
                    Label { text: "Categoria"; font.bold: true; Layout.alignment: Qt.AlignHCenter; padding: 4 }
                    ListView {
                        id: listaCatPopup
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        model: ["Automático", "Downloads", "Documents", "Videos", "Music", "Pictures"]
                        delegate: ItemDelegate {
                            width: listaCatPopup.width
                            height: 30
                            text: modelData
                            highlighted: ListView.isCurrentItem
                            onClicked: { listaCatPopup.currentIndex = index; atualizarPastaPreview(modelData) }
                        }
                    }
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 8

                TabBar {
                    id: barAbasNovo
                    Layout.fillWidth: true
                    TabButton { text: "Geral" }
                    TabButton { text: "Avançado" }
                }

                StackLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    currentIndex: barAbasNovo.currentIndex

                    GridLayout {
                        columns: 2
                        rowSpacing: 8
                        columnSpacing: 10
                        Label { text: "URI:" }
                        RowLayout {
                            Layout.fillWidth: true
                            TextField { id: campoUrl; Layout.fillWidth: true; placeholderText: "https://..." }
                            Button { text: "Colar"; onClicked: { campoUrl.clear(); campoUrl.paste() } }
                        }
                        Label { text: "Arquivo:" }
                        TextField { id: campoNome; Layout.fillWidth: true; placeholderText: "Automático (detecta do servidor)" }
                        Label { text: "Pasta:" }
                        TextField { id: campoPasta; Layout.fillWidth: true; text: "Pasta Automática (Downloads / Videos / Music...)" }
                        Label { text: "Referenciador:" }
                        TextField { id: campoReferer; Layout.fillWidth: true; placeholderText: "Opcional" }
                        Label { text: "Status:" }
                        RowLayout {
                            RadioButton { id: radioExecutavel; text: "Executável"; checked: true }
                            RadioButton { id: radioPausado; text: "Pausado" }
                        }
                        Label { text: "Conexões:" }
                        RowLayout {
                            SpinBox { id: spinConexoesPopup; from: 1; to: 16; value: 8 }
                            Label { text: "  Limite vel.:" }
                            TextField { id: campoLimitePopup; text: "0"; Layout.preferredWidth: 80; placeholderText: "0 = livre" }
                        }
                    }

                    GridLayout {
                        columns: 2
                        rowSpacing: 10
                        columnSpacing: 10
                        Label { text: "Usuário:" }
                        TextField { id: campoUser; Layout.fillWidth: true; placeholderText: "Opcional (HTTP/FTP)" }
                        Label { text: "Senha:" }
                        TextField { id: campoPass; Layout.fillWidth: true; echoMode: TextInput.Password; placeholderText: "Opcional" }
                        Item { Layout.columnSpan: 2; Layout.fillHeight: true }
                    }
                }
            }
        }

        onAccepted: {
            var catEsc = listaCatPopup.model[listaCatPopup.currentIndex]
            var pastaEnv = campoPasta.text.indexOf("(Auto)") !== -1 ? "" : campoPasta.text
            backend.adicionarDownloadDetalhado(campoUrl.text, catEsc, campoNome.text, pastaEnv, campoReferer.text, spinConexoesPopup.value, campoLimitePopup.text, radioPausado.checked, campoUser.text, campoPass.text)
        }
    }

    Dialog {
        id: dialogoConfig
        title: "Configurações — uGet Qt"
        modal: true
        standardButtons: Dialog.Save | Dialog.Cancel
        anchors.centerIn: Overlay.overlay
        width: 480
        GridLayout {
            anchors.fill: parent
            columns: 2
            rowSpacing: 12
            columnSpacing: 12
            Label { text: "Conexões máximas por arquivo (aria2):" }
            SpinBox { id: spinConexoes; from: 1; to: 16; value: 8 }
            Label { text: "Downloads simultâneos:" }
            SpinBox { id: spinSimultaneos; from: 1; to: 10; value: 3 }
            Label { text: "Limite de velocidade (ex: 500K, 2M ou 0):" }
            TextField { id: campoLimite; text: "0"; Layout.fillWidth: true }
            CheckBox { id: checkClipboard; text: "Monitorar área de transferência"; Layout.columnSpan: 2 }
            CheckBox { id: checkSilencioso; text: "Monitor trabalha silenciosamente"; Layout.columnSpan: 2 }
            CheckBox { id: checkAutostart; text: "Iniciar automaticamente com o sistema"; Layout.columnSpan: 2 }
            Label { text: i18n.t.idioma }
            ComboBox {
                id: comboLang
                Layout.fillWidth: true
                model: i18n.disponiveis
                textRole: "nome"
                valueRole: "codigo"
                currentIndex: Math.max(0, indexOfValue(i18n.atual))
                onActivated: i18n.mudarIdioma(currentValue)
            }
        }
        onAccepted: backend.salvarConfig(spinConexoes.value, spinSimultaneos.value, campoLimite.text, checkClipboard.checked, checkSilencioso.checked, checkAutostart.checked)
    }

    Dialog {
        id: dialogoDoc
        title: i18n.t.doc + " — uGet Qt 1.0"
        modal: true
        standardButtons: Dialog.Close
        anchors.centerIn: Overlay.overlay
        width: 680
        height: 460
        ColumnLayout {
            anchors.fill: parent
            spacing: 8
            RowLayout {
                Button { text: "README.md"; onClicked: textoDoc.text = backend.lerDocumentacao("README.md") }
                Button { text: "GUIA_INSTALACAO.md"; onClicked: textoDoc.text = backend.lerDocumentacao("GUIA_INSTALACAO.md") }
            }
            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                TextArea { id: textoDoc; readOnly: true; wrapMode: TextArea.WordWrap; textFormat: TextEdit.MarkdownText }
            }
        }
    }

    Dialog {
        id: dialogoSobre
        title: "Sobre o uGet Qt"
        modal: true
        standardButtons: Dialog.Close
        anchors.centerIn: Overlay.overlay
        width: 460
        ColumnLayout {
            anchors.fill: parent
            spacing: 10
            Image { source: "file:///usr/share/icons/hicolor/scalable/apps/uget-icon.svg"; sourceSize.width: 96; sourceSize.height: 96; Layout.alignment: Qt.AlignHCenter }
            Label { text: "uGet Qt 1.0"; font.bold: true; font.pixelSize: 18; Layout.alignment: Qt.AlignHCenter }
            Label { text: "Gerenciador de downloads multiplataforma (Qt6 / QML + aria2)"; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            MenuSeparator { Layout.fillWidth: true }
            Label { text: "Portado e Desenvolvido por: Claudinei Pires Cruz\nCriador do uGet original: C.H. Huang (黃正雄)\nGerente de Projeto do uGet: Michael Tunnell (visuex.com)"; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            Label { text: "Copyright (C) 2026-2027 Claudinei Pires Cruz (Versão Qt)\nCopyright (C) 2005-2020 C.H. Huang (uGet original)\nLicenciado sob GNU LGPL / GPL"; font.pixelSize: 11; opacity: 0.8; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        }
    }

    Dialog {
        id: dialogoPropCat
        title: i18n.t.prop_cat + " (" + catEditando + ")"
        modal: true
        standardButtons: Dialog.Save | Dialog.Cancel
        anchors.centerIn: Overlay.overlay
        width: 500
        GridLayout {
            anchors.fill: parent
            columns: 2
            rowSpacing: 12
            columnSpacing: 10
            Label { text: "Categoria:" }
            Label { text: catEditando; font.bold: true }
            Label { text: "Pasta padrão:" }
            TextField { id: campoPastaCat; Layout.fillWidth: true }
            Label { text: "Extensões associadas:" }
            TextField { id: campoExtsCat; Layout.fillWidth: true }
            Label { text: "Conexões máximas:" }
            SpinBox { id: spinConexCat; from: 1; to: 16; value: 8 }
        }
        onAccepted: backend.salvarPropCategoria(catEditando, campoPastaCat.text, campoExtsCat.text, spinConexCat.value)
    }
}
