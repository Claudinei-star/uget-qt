import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: janela
    visible: true
    width: 1080
    height: 620
    title: "uGet Qt"
    color: Qt.rgba(sysPal.window.r, sysPal.window.g, sysPal.window.b, 0.88)

    SystemPalette { id: sysPal; colorGroup: SystemPalette.Active }

    property string filtroStatus: "Todos"
    property string filtroCategoria: "Todas"
    property string gidSelecionado: ""
    property string pastaSelecionada: ""

    Dialogos { id: dialogos }

    Connections {
        target: backend
        function onAbrirPopupLink(url, nome, cat) {
            janela.show()
            janela.raise()
            janela.requestActivate()
            dialogos.abrirNovo(url, nome, cat)
        }
    }

    onClosing: function(close) {
        if (trayAtivo) {
            close.accepted = false
            janela.hide()
        }
    }

    menuBar: MenuBar {
        background: Rectangle { color: Qt.rgba(sysPal.window.r, sysPal.window.g, sysPal.window.b, 0.75) }
        Menu {
            title: i18n.t.arq
            Action { text: "Novo download..."; shortcut: "Ctrl+N"; onTriggered: dialogos.abrirNovo("", "", "Automático") }
            Action { text: "Nova categoria..."; onTriggered: dialogos.abrirConfig() }
            MenuSeparator {}
            Action { text: "Colar URL da área de transferência"; onTriggered: { taClip.clear(); taClip.paste(); dialogos.abrirNovo(taClip.text, "", "Automático") } }
            MenuSeparator {}
            Action { text: "Sair"; shortcut: "Ctrl+Q"; onTriggered: Qt.quit() }
        }
        Menu {
            title: i18n.t.edit
            Action { id: acaoClip; text: "Monitor de área de transferência"; checkable: true; checked: true; onTriggered: backend.setMonitorarClipboard(checked) }
            MenuSeparator {}
            Action { text: "Configurações..."; onTriggered: dialogos.abrirConfig() }
        }
        Menu {
            title: i18n.t.ver
            Action { text: "Barra de ferramentas"; checkable: true; checked: true; onTriggered: toolbar.visible = checked }
            Action { text: "Barra de status"; checkable: true; checked: true; onTriggered: rodape.visible = checked }
            Action { text: "Categoria"; checkable: true; checked: true; onTriggered: painelLateral.visible = checked }
        }
        Menu {
            title: i18n.t.cat_menu
            Action { text: "Nova categoria..."; onTriggered: dialogos.abrirConfig() }
            Action { text: i18n.t.prop_cat; onTriggered: dialogos.abrirPropCat(filtroCategoria) }
        }
        Menu {
            title: i18n.t.baixar
            Action { text: i18n.t.novo; shortcut: "Ctrl+N"; onTriggered: dialogos.abrirNovo("", "", "Automático") }
            Action { text: "Deletar entrada"; shortcut: "Delete"; enabled: gidSelecionado !== ""; onTriggered: { backend.removerDownload(gidSelecionado, false); gidSelecionado = "" } }
            Action { text: "Deletar entrada e arquivo"; shortcut: "Ctrl+Delete"; enabled: gidSelecionado !== ""; onTriggered: { backend.removerDownload(gidSelecionado, true); gidSelecionado = "" } }
            MenuSeparator {}
            Action { text: "Abrir pasta de conteúdo"; shortcut: "Shift+Return"; enabled: pastaSelecionada !== ""; onTriggered: backend.abrirPasta(pastaSelecionada) }
            MenuSeparator {}
            Action { text: "Forçar início"; enabled: gidSelecionado !== ""; onTriggered: backend.retomarDownload(gidSelecionado) }
            Action { text: i18n.t.pausar; enabled: gidSelecionado !== ""; onTriggered: backend.pausarDownload(gidSelecionado) }
        }
        Menu {
            title: i18n.t.idioma_menu
            Repeater {
                model: i18n.disponiveis
                delegate: MenuItem {
                    text: modelData.nome
                    checkable: true
                    checked: i18n.atual === modelData.codigo
                    onTriggered: i18n.mudarIdioma(modelData.codigo)
                }
            }
        }
        Menu {
            title: i18n.t.ajuda
            Action { text: i18n.t.doc; onTriggered: dialogos.abrirDoc() }
            Action { text: i18n.t.sobre; onTriggered: dialogos.abrirSobre() }
        }
    }

    Menu {
        id: menuContexto
        property string itemGid: ""
        property string itemFolder: ""
        property string itemName: ""

        Action {
            text: "Abrir arquivo"
            onTriggered: backend.abrirArquivo(menuContexto.itemFolder, menuContexto.itemName)
        }
        Action {
            text: i18n.t.abrir_pasta
            onTriggered: backend.abrirPasta(menuContexto.itemFolder)
        }
        MenuSeparator {}
        Action {
            text: i18n.t.del_ent
            onTriggered: {
                backend.removerDownload(menuContexto.itemGid, false)
                if (gidSelecionado === menuContexto.itemGid) gidSelecionado = ""
            }
        }
        Action {
            text: i18n.t.del_arq
            onTriggered: {
                backend.removerDownload(menuContexto.itemGid, true)
                if (gidSelecionado === menuContexto.itemGid) gidSelecionado = ""
            }
        }
    }

    TextEdit { id: taClip; visible: false }

    header: ToolBar {
        id: toolbar
        background: Rectangle { color: Qt.rgba(sysPal.button.r, sysPal.button.g, sysPal.button.b, 0.72) }
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 8
            spacing: 4
            ToolButton { icon.name: "document-new"; text: i18n.t.novo; onClicked: dialogos.abrirNovo("", "", "Automático") }
            ToolButton { icon.name: "document-properties"; text: i18n.t.config; onClicked: dialogos.abrirConfig() }
            ToolSeparator {}
            ToolButton { icon.name: "media-playback-start"; text: i18n.t.iniciar; enabled: gidSelecionado !== ""; onClicked: backend.retomarDownload(gidSelecionado) }
            ToolButton { icon.name: "media-playback-pause"; text: i18n.t.pausar; enabled: gidSelecionado !== ""; onClicked: backend.pausarDownload(gidSelecionado) }
            ToolButton { icon.name: "folder-open"; text: i18n.t.pasta; enabled: pastaSelecionada !== ""; onClicked: backend.abrirPasta(pastaSelecionada) }
            ToolButton { icon.name: "edit-delete"; text: i18n.t.deletar; enabled: gidSelecionado !== ""; onClicked: { backend.removerDownload(gidSelecionado, false); gidSelecionado = "" } }
            Item { Layout.fillWidth: true }
        }
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            id: painelLateral
            Layout.preferredWidth: 235
            Layout.fillHeight: true
            color: Qt.rgba(sysPal.window.r, sysPal.window.g, sysPal.window.b, 0.65)
            border.color: sysPal.mid
            border.width: 1

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 6
                spacing: 2

                Label { text: "Status"; font.bold: true; Layout.alignment: Qt.AlignHCenter; opacity: 0.85 }
                Repeater {
                    model: [
                        { rotulo: i18n.t.todos, chave: "Todos", icone: "view-list-details" },
                        { rotulo: i18n.t.ativo, chave: i18n.t.ativo, icone: "media-playback-start" },
                        { rotulo: i18n.t.fila, chave: i18n.t.fila, icone: "media-playback-pause" },
                        { rotulo: i18n.t.fim, chave: i18n.t.fim, icone: "emblem-default" },
                        { rotulo: i18n.t.rec, chave: i18n.t.rec, icone: "user-trash" }
                    ]
                    delegate: ItemDelegate {
                        Layout.fillWidth: true
                        height: 30
                        highlighted: filtroStatus === modelData.chave
                        onClicked: filtroStatus = modelData.chave
                        RowLayout {
                            anchors.fill: parent; anchors.leftMargin: 8; anchors.rightMargin: 8
                            Label { text: modelData.rotulo; Layout.fillWidth: true; color: highlighted ? sysPal.highlightedText : sysPal.text }
                            Label { text: downloadModel.contadores[modelData.chave] || 0; color: highlighted ? sysPal.highlightedText : sysPal.text; opacity: 0.8 }
                        }
                    }
                }

                Label { text: "Categoria"; font.bold: true; Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 8; opacity: 0.85 }
                Repeater {
                    model: [
                        { rotulo: i18n.t.todas_cat, chave: "Todas" },
                        { rotulo: "/home/Claudinei/Downloads", chave: "Downloads" },
                        { rotulo: "/home/Claudinei/Documents", chave: "Documents" },
                        { rotulo: "/home/Claudinei/Videos", chave: "Videos" },
                        { rotulo: "/home/Claudinei/Music", chave: "Music" },
                        { rotulo: "/home/Claudinei/Pictures", chave: "Pictures" }
                    ]
                    delegate: ItemDelegate {
                        Layout.fillWidth: true
                        height: 30
                        highlighted: filtroCategoria === modelData.chave
                        onClicked: filtroCategoria = modelData.chave
                        RowLayout {
                            anchors.fill: parent; anchors.leftMargin: 8; anchors.rightMargin: 8
                            Label { text: modelData.rotulo; elide: Text.ElideMiddle; Layout.fillWidth: true; color: highlighted ? sysPal.highlightedText : sysPal.text }
                            Label { text: downloadModel.contadores[modelData.chave] || 0; color: highlighted ? sysPal.highlightedText : sysPal.text; opacity: 0.8 }
                        }
                    }
                }
                Item { Layout.fillHeight: true }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            Rectangle {
                Layout.fillWidth: true
                height: 30
                color: Qt.rgba(sysPal.button.r, sysPal.button.g, sysPal.button.b, 0.78)
                border.color: sysPal.mid; border.width: 1
                RowLayout {
                    anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 10; spacing: 8
                    Label { text: i18n.t.nome; font.bold: true; Layout.fillWidth: true }
                    Label { text: i18n.t.concluido; font.bold: true; Layout.preferredWidth: 75 }
                    Label { text: i18n.t.tamanho; font.bold: true; Layout.preferredWidth: 75 }
                    Label { text: "%"; font.bold: true; Layout.preferredWidth: 50 }
                    Label { text: i18n.t.transcorrido; font.bold: true; Layout.preferredWidth: 80 }
                    Label { text: i18n.t.restante; font.bold: true; Layout.preferredWidth: 70 }
                    Label { text: i18n.t.velocidade; font.bold: true; Layout.preferredWidth: 80 }
                    Label { text: i18n.t.adicionado; font.bold: true; Layout.preferredWidth: 95 }
                }
            }

            ListView {
                id: listaView
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                model: downloadModel

                delegate: ItemDelegate {
                    width: listaView.width
                    visible: (filtroStatus === "Todos" || model.status === filtroStatus) && (filtroCategoria === "Todas" || model.category === filtroCategoria)
                    height: visible ? 36 : 0
                    highlighted: gidSelecionado === model.gid
                    onClicked: { gidSelecionado = model.gid; pastaSelecionada = model.folder }
                    onDoubleClicked: backend.abrirArquivo(model.folder, model.name)
                    MouseArea {
                        anchors.fill: parent
                        acceptedButtons: Qt.RightButton
                        onClicked: function(mouse) {
                            gidSelecionado = model.gid
                            pastaSelecionada = model.folder
                            menuContexto.itemGid = model.gid
                            menuContexto.itemFolder = model.folder
                            menuContexto.itemName = model.name
                            menuContexto.popup()
                        }
                    }

                    RowLayout {
                        anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 10; spacing: 8
                        Label { text: model.name; elide: Text.ElideMiddle; Layout.fillWidth: true; color: highlighted ? sysPal.highlightedText : sysPal.text }
                        Label { text: model.completed; Layout.preferredWidth: 75; color: highlighted ? sysPal.highlightedText : sysPal.text }
                        Label { text: model.size; Layout.preferredWidth: 75; color: highlighted ? sysPal.highlightedText : sysPal.text }
                        Label { text: model.progress + "%"; Layout.preferredWidth: 50; color: highlighted ? sysPal.highlightedText : sysPal.text }
                        Label { text: model.elapsed; Layout.preferredWidth: 80; color: highlighted ? sysPal.highlightedText : sysPal.text }
                        Label { text: model.remaining; Layout.preferredWidth: 70; color: highlighted ? sysPal.highlightedText : sysPal.text }
                        Label { text: model.speed; Layout.preferredWidth: 80; color: highlighted ? sysPal.highlightedText : sysPal.text }
                        Label { text: model.addedOn; Layout.preferredWidth: 95; color: highlighted ? sysPal.highlightedText : sysPal.text }
                    }
                }
            }
        }
    }

    footer: Rectangle {
        id: rodape
        height: 26
        color: Qt.rgba(sysPal.window.r, sysPal.window.g, sysPal.window.b, 0.8)
        border.color: sysPal.mid; border.width: 1
        RowLayout {
            anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 16
            Label { text: "" + i18n.t.motor_ativo + ""; opacity: 0.75; font.pixelSize: 12 }
            Item { Layout.fillWidth: true }
            Label { text: "↓ " + backend.velGlobalDown; font.pixelSize: 12 }
            Label { text: "   ↑ " + backend.velGlobalUp; font.pixelSize: 12 }
        }
    }
}
