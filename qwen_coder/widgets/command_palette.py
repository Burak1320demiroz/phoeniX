from typing import Callable, Dict, List, Tuple
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QListWidget, QListWidgetItem
from PyQt6.QtCore import Qt


class CommandPalette(QDialog):
    """Minimal Cursor-like command palette with fuzzy filtering."""

    def __init__(self, commands: List[Tuple[str, Callable[[], None]]], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Command Palette")
        self.setModal(True)
        self.setMinimumWidth(520)
        
        self.setStyleSheet(
            """
            QDialog {
                background-color: #000000; /* Ana Renk: Siyah Arka Plan */
                border: 1px solid #FFFFFF; /* İkincil Renk: Keskin Beyaz Çerçeve */
            }
            QLineEdit {
                background-color: #000000; /* Siyah Arka Plan */
                color: #FFFFFF;           /* Beyaz Yazı Rengi */
                border: none;             /* Üst ve yan çerçeveler kaldırıldı */
                border-bottom: 1px solid #FFFFFF; /* Sadece altta beyaz çizgi */
                padding: 10px;
                font-size: 14px;
            }
            QListWidget {
                background-color: #000000; /* Siyah Arka Plan */
                color: #FFFFFF;           /* Beyaz Yazı Rengi */
                border: none;             /* Liste etrafında çerçeve yok */
            }
            QListWidget::item {
                padding: 8px;
            }
            /* Seçili öğe, renkleri tersine çevirir */
            QListWidget::item:selected {
                background-color: #FFFFFF; /* Vurgu Rengi: Beyaz Arka Plan */
                color: #000000;           /* Vurgu Rengi: Siyah Yazı */
            }
            """
        )
        self._commands = commands
        self._map: Dict[str, Callable[[], None]] = {label: fn for label, fn in commands}

        layout = QVBoxLayout(self)
        # Daha temiz bir görünüm için layout kenar boşluklarını sıfırla
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.input = QLineEdit(self)
        self.input.setPlaceholderText("Bir komut yazın...")
        self.listing = QListWidget(self)
        layout.addWidget(self.input)
        layout.addWidget(self.listing)

        for label, _ in self._commands:
            QListWidgetItem(label, self.listing)

        self.input.textChanged.connect(self._filter)
        self.listing.itemActivated.connect(self._run_selected)

    def _filter(self, text: str):
        self.listing.clear()
        text_lower = text.lower()
        if not text_lower:
            # Filtre boşsa tüm komutları göster
            for label, _ in self._commands:
                QListWidgetItem(label, self.listing)
            return

        for label, _ in self._commands:
            if self._fuzzy_match(text_lower, label.lower()):
                QListWidgetItem(label, self.listing)
        
        # Filtreleme sonrası ilk öğeyi seçili yap
        if self.listing.count() > 0:
            self.listing.setCurrentRow(0)

    def _fuzzy_match(self, query: str, target: str) -> bool:
        # Daha gelişmiş bir sıralı eşleşme
        query_idx = 0
        target_idx = 0
        while query_idx < len(query) and target_idx < len(target):
            if query[query_idx] == target[target_idx]:
                query_idx += 1
            target_idx += 1
        return query_idx == len(query)

    def _run_selected(self):
        # Enter'a basıldığında veya çift tıklandığında çalışır
        selected_items = self.listing.selectedItems()
        if not selected_items:
            # Eğer fare ile seçim yapılmadıysa, mevcut satırı al
            if self.listing.count() > 0:
                item = self.listing.currentItem()
            else:
                return # Liste boşsa çık
        else:
            item = selected_items[0]

        if item:
            label = item.text()
            fn = self._map.get(label)
            if fn:
                self.accept()
                fn()

    def keyPressEvent(self, event):
        # Enter tuşuna basıldığında _run_selected fonksiyonunu tetikle
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            self._run_selected()
        else:
            super().keyPressEvent(event)