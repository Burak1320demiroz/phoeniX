import os
import shutil
import subprocess
import sys
from PyQt6.QtWidgets import (
    QTreeWidget, QTreeWidgetItem, QMenu, QMessageBox, QInputDialog, QStyle
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction
import qtawesome as qta

# =============================================================================
# TEMA ve İKON YAPILANDIRMASI
# =============================================================================
# PhoeniX unified tema için renk paletleri ve ikon setleri.
# Tek tema sistemi - PhoeniX futuristic dark theme.
THEMES = {
    'unified': {
        'background-color': '#0f0f0f',
        'color': '#B0E0E6',
        'item-padding': '5px 8px',
        'item-hover-background': 'rgba(176, 240, 176, 0.1)',
        'item-selected-background': 'rgba(65, 105, 225, 0.3)',
        'item-selected-color': '#FFFFFF',
        'border': '1px solid rgba(176, 224, 230, 0.2)',
        'outline': 'none',
        'icons': {
'file': ('fa5s.file-code-o', '#B0E0E6'),
'folder': ('fa5s.folder-o', '#B0E0E6'),
'folder-open': ('fa5s.folder-open-o', '#B0E0E6'),
'new-file': ('fa5s.file-text-o', '#B0F0B0'),
'new-folder': ('fa5s.folder-plus', '#B0F0B0'),
'rename': ('fa5s.pencil', '#87CEEB'),
'delete': ('fa5s.trash-o', '#e57373'),
'open': ('fa5s.external-link', '#B0E0E6'),
'refresh': ('fa5s.refresh', '#87CEEB'),
'open-external': ('fa5s.folder', '#B0E0E6')
        }
    }
}


class EnhancedFileExplorer(QTreeWidget):
    """
    VSCode ve Cursor benzeri modern bir görünüme ve gelişmiş işlevselliğe sahip,
    tema desteği sunan dosya gezgini widget'ı.

    Signals:
        file_opened (pyqtSignal): Bir dosyaya çift tıklandığında dosya yolunu yayınlar.
    """

    file_opened = pyqtSignal(str)

    def __init__(self, parent=None):
        """FileExplorer'ı başlatır."""
        super().__init__(parent)
        self.current_theme_name = ''
        self.theme_config = {}
        self.icons = {}

        self.setHeaderLabel("Proje Gezgini")
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

        self.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.itemExpanded.connect(self.on_item_expanded)
        self.itemCollapsed.connect(self.on_item_collapsed)

        self.set_theme('unified')  # PhoeniX unified tema

    def set_theme(self, theme_name: str = 'unified'):
        """
        Gezginin görsel temasını ayarlar (PhoeniX unified tema).
        """
        if theme_name not in THEMES:
            raise ValueError(f"Tema '{theme_name}' bulunamadı. Kullanılabilir temalar: {list(THEMES.keys())}")

        self.current_theme_name = theme_name
        self.theme_config = THEMES[theme_name]

        # Stil sayfasını tema renklerine göre oluştur ve uygula
        style_sheet = f"""
            QTreeWidget {{
                background-color: {self.theme_config['background-color']};
                color: {self.theme_config['color']};
                border: {self.theme_config['border']};
                outline: {self.theme_config['outline']};
                font-size: 14px;
            }}
            QTreeWidget::item {{
                padding: {self.theme_config['item-padding']};
            }}
            QTreeWidget::item:hover {{
                background-color: {self.theme_config['item-hover-background']};
            }}
            QTreeWidget::item:selected {{
                background-color: {self.theme_config['item-selected-background']};
                color: {self.theme_config['item-selected-color']};
            }}
        """
        self.setStyleSheet(style_sheet)
        self._load_icons()

    def _load_icons(self):
        """Temaya uygun ikonları `qtawesome` kullanarak yükler."""
        icon_config = self.theme_config['icons']
        for key, (icon_name, color) in icon_config.items():
            if icon_name == 'fa5s.file-code-o':
                icon_name = 'fa5s.file-code'
        self.icons[key] = qta.icon(icon_name, color=color)

    def load_directory(self, path: str):
        """Belirtilen dizin yolunu ağaç yapısına kök olarak yükler."""
        self.clear()
        if not os.path.isdir(path):
            return

        dir_name = os.path.basename(path) or path
        root = QTreeWidgetItem(self, [dir_name])
        root.setData(0, Qt.ItemDataRole.UserRole, path)
        root.setIcon(0, self.icons['folder-open'])
        self._add_children(root, path)
        self.expandItem(root)

    def _add_children(self, parent_item: QTreeWidgetItem, path: str):
        """
        Bir üst öğenin altına (klasöre) ait dosya ve alt klasörleri ekler.
        Bu metod, "tembel yükleme" (lazy loading) için kullanılır.
        """
        # "Yükleniyor..." öğesini temizle
        if parent_item.childCount() > 0 and parent_item.child(0).text(0) == "Yükleniyor...":
            parent_item.takeChild(0)

        try:
            items = sorted(os.listdir(path), key=lambda s: s.lower())
            for name in items:
                if name.startswith('.'):  # Gizli dosyaları atla
                    continue

                full_path = os.path.join(path, name)
                child_item = QTreeWidgetItem(parent_item, [name])
                child_item.setData(0, Qt.ItemDataRole.UserRole, full_path)

                if os.path.isdir(full_path):
                    child_item.setIcon(0, self.icons['folder'])
                    # İçinde öğe varsa genişletme imkanı sağla
                    if any(not f.startswith('.') for f in os.listdir(full_path)):
                        # Tembel yükleme için geçici bir öğe ekle
                        placeholder = QTreeWidgetItem(child_item, ["Yükleniyor..."])
                else:
                    child_item.setIcon(0, self.icons['file'])
        except PermissionError:
            error_item = QTreeWidgetItem(parent_item, ["Erişim Engellendi"])
            error_item.setDisabled(True)

    def on_item_double_clicked(self, item: QTreeWidgetItem, column: int):
        """Bir öğeye çift tıklandığında dosyayı açar veya klasörü genişletir."""
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path and os.path.isfile(path):
            self.file_opened.emit(path)

    def on_item_expanded(self, item: QTreeWidgetItem):
        """Bir klasör öğesi genişletildiğinde içeriğini yükler."""
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path and os.path.isdir(path):
            item.setIcon(0, self.icons.get('folder-open', self.icons['folder']))
            # Tembel yükleme: Eğer içinde sadece "Yükleniyor..." varsa, gerçek içeriği yükle
            if item.childCount() == 1 and item.child(0).text(0) == "Yükleniyor...":
                self._add_children(item, path)

    def on_item_collapsed(self, item: QTreeWidgetItem):
        """Bir klasör öğesi daraltıldığında ikonunu değiştirir."""
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path and os.path.isdir(path):
            item.setIcon(0, self.icons.get('folder', QStyle.StandardPixmap.SP_DirIcon))

    def show_context_menu(self, position):
        """Sağ tıklama pozisyonunda içerik menüsünü oluşturur ve gösterir."""
        item = self.itemAt(position)
        if not item:
            return

        path = item.data(0, Qt.ItemDataRole.UserRole)
        is_dir = os.path.isdir(path)
        
        menu = QMenu(self)
        
        # Eylem oluşturmayı kolaylaştıran yardımcı fonksiyon
        def add_action(text, icon_key, slot):
            action = QAction(self.icons.get(icon_key), text, self)
            action.triggered.connect(slot)
            menu.addAction(action)

        # Dosya ve klasörler için ortak eylemler
        add_action("Yeni Dosya...", 'new-file', lambda: self.create_new_item(item, is_folder=False))
        add_action("Yeni Klasör...", 'new-folder', lambda: self.create_new_item(item, is_folder=True))
        menu.addSeparator()

        add_action("Yeniden Adlandır", 'rename', lambda: self.rename_item(item))
        add_action("Sil", 'delete', lambda: self.delete_item(item))
        menu.addSeparator()
        
        add_action("Yenile", 'refresh', lambda: self.refresh_item(item))
        add_action("Bulunduğu Klasörü Aç", 'open-external', lambda: self.open_in_file_explorer(path))
        
        menu.exec(self.mapToGlobal(position))

    def create_new_item(self, parent_item: QTreeWidgetItem, is_folder: bool):
        """Yeni bir dosya veya klasör oluşturur."""
        parent_path = parent_item.data(0, Qt.ItemDataRole.UserRole)
        if os.path.isfile(parent_path):
            parent_path = os.path.dirname(parent_path)

        title = "Yeni Klasör Oluştur" if is_folder else "Yeni Dosya Oluştur"
        label = "Klasör adı:" if is_folder else "Dosya adı:"
        name, ok = QInputDialog.getText(self, title, label)

        if ok and name:
            new_path = os.path.join(parent_path, name)
            try:
                if os.path.exists(new_path):
                    raise IOError("Aynı isimde bir dosya veya klasör zaten mevcut.")
                if is_folder:
                    os.makedirs(new_path)
                else:
                    open(new_path, 'a').close()
                
                # Ağaç yapısını yenilemek yerine sadece yeni öğeyi ekle
                self.refresh_item(parent_item)

            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Oluşturma başarısız: {e}")

    def rename_item(self, item: QTreeWidgetItem):
        """Seçili öğeyi yeniden adlandırır."""
        old_path = item.data(0, Qt.ItemDataRole.UserRole)
        old_name = os.path.basename(old_path)
        new_name, ok = QInputDialog.getText(self, "Yeniden Adlandır", f"Yeni adı girin:", text=old_name)

        if ok and new_name and new_name != old_name:
            new_path = os.path.join(os.path.dirname(old_path), new_name)
            try:
                os.rename(old_path, new_path)
                item.setText(0, new_name)
                item.setData(0, Qt.ItemDataRole.UserRole, new_path)
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Yeniden adlandırma başarısız: {e}")

    def delete_item(self, item: QTreeWidgetItem):
        """Seçili öğeyi siler."""
        path = item.data(0, Qt.ItemDataRole.UserRole)
        name = os.path.basename(path)
        
        reply = QMessageBox.question(
            self, "Silme Onayı", f"'{name}' öğesini kalıcı olarak silmek istediğinizden emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if os.path.isfile(path):
                    os.remove(path)
                elif os.path.isdir(path):
                    shutil.rmtree(path)
                
                parent = item.parent()
                if parent:
                    parent.removeChild(item)
                else:
                    self.takeTopLevelItem(self.indexOfTopLevelItem(item))
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Silme işlemi başarısız: {e}")

    def refresh_item(self, item: QTreeWidgetItem):
        """Bir klasörün içeriğini yeniler."""
        path = item.data(0, Qt.ItemDataRole.UserRole)
        
        # Eğer bir dosya ise, onun bulunduğu klasörü yenile
        target_item = item
        if os.path.isfile(path):
            target_item = item.parent()
            if not target_item: return # Kök dosya ise işlem yapma
            path = target_item.data(0, Qt.ItemDataRole.UserRole)

        # Çocukları temizle ve yeniden yükle
        target_item.takeChildren()
        self._add_children(target_item, path)
        target_item.setExpanded(True)

    def open_in_file_explorer(self, path: str):
        """Verilen yolu sistemin dosya gezgininde açar."""
        try:
            if sys.platform == 'win32':
                os.startfile(os.path.normpath(path))
            elif sys.platform == 'darwin': # macOS
                subprocess.Popen(['open', path])
            else: # Linux
                subprocess.Popen(['xdg-open', path])
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Dosya gezgini açılamadı: {e}")