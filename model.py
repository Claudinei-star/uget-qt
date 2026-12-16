from PyQt6.QtCore import QAbstractListModel, Qt, QModelIndex, pyqtSignal, pyqtProperty

class DownloadModel(QAbstractListModel):
    contadoresMudaram = pyqtSignal()

    ROLES = {
        Qt.ItemDataRole.UserRole + 1: b"name",
        Qt.ItemDataRole.UserRole + 2: b"completed",
        Qt.ItemDataRole.UserRole + 3: b"size",
        Qt.ItemDataRole.UserRole + 4: b"progress",
        Qt.ItemDataRole.UserRole + 5: b"elapsed",
        Qt.ItemDataRole.UserRole + 6: b"remaining",
        Qt.ItemDataRole.UserRole + 7: b"speed",
        Qt.ItemDataRole.UserRole + 8: b"uploadSpeed",
        Qt.ItemDataRole.UserRole + 9: b"ratio",
        Qt.ItemDataRole.UserRole + 10: b"retries",
        Qt.ItemDataRole.UserRole + 11: b"addedOn",
        Qt.ItemDataRole.UserRole + 12: b"status",
        Qt.ItemDataRole.UserRole + 13: b"category",
        Qt.ItemDataRole.UserRole + 14: b"gid",
        Qt.ItemDataRole.UserRole + 15: b"folder",
    }

    def __init__(self):
        super().__init__()
        self._items = []

    def rowCount(self, parent=QModelIndex()):
        return len(self._items)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not (0 <= index.row() < len(self._items)):
            return None
        key = self.ROLES.get(role)
        return self._items[index.row()].get(key.decode()) if key else None

    def roleNames(self):
        return self.ROLES

    def update_or_add(self, item):
        for i, ex in enumerate(self._items):
            if ex["gid"] == item["gid"]:
                self._items[i] = item
                self.dataChanged.emit(self.index(i), self.index(i))
                self.contadoresMudaram.emit()
                return
        self.beginInsertRows(QModelIndex(), 0, 0)
        self._items.insert(0, item)
        self.endInsertRows()
        self.contadoresMudaram.emit()

    def clear_all(self):
        self.beginResetModel()
        self._items.clear()
        self.endResetModel()
        self.contadoresMudaram.emit()

    @pyqtProperty("QVariantMap", notify=contadoresMudaram)
    def contadores(self):
        c = {"Todos": len(self._items), "Ativo": 0, "Enfileiramento": 0, "Finalizado": 0, "Reciclado": 0,
             "Todas": len(self._items), "Downloads": 0, "Documents": 0, "Videos": 0, "Music": 0, "Pictures": 0}
        for it in self._items:
            st = it.get("status", "")
            cat = it.get("category", "")
            if st in c: c[st] += 1
            if cat in c: c[cat] += 1
        return c
