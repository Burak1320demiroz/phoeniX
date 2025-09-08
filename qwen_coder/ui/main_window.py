import os
import traceback
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QSplitter, QTabWidget,
    QFileDialog, QMessageBox, QStatusBar, QLabel, QToolBar, QPushButton
)
from PyQt6.QtGui import QIcon, QFont, QPalette, QColor, QAction
from PyQt6.QtCore import Qt, QTimer, QSettings, QUrl
from PyQt6.QtGui import QDesktopServices

# Local imports
from qwen_coder.config.settings import AppConfig
from qwen_coder.widgets.file_explorer import EnhancedFileExplorer
from qwen_coder.widgets.editor import ProfessionalCodeEditor
from qwen_coder.widgets.terminal import CursorTerminalWidget
from qwen_coder.widgets.chat_panel import EnhancedChatPanel
from qwen_coder.widgets.command_palette import CommandPalette
from qwen_coder.widgets.quick_open import QuickOpen
from qwen_coder.ui.cursor_theme import CursorManager, CursorTheme
from qwen_coder.ui.cursor_styles import CursorStyles, CursorStateManager


# ==============================================================================
# 🚀 ANA UYGULAMA PENCERESİ — ProfessionalQwenCoder
# ==============================================================================
class ProfessionalQwenCoder(QMainWindow):
    """PhoeniX IDE — Ana pencere sınıfı. Menüler, düzen, temalar ve bileşenleri yönetir."""

    def __init__(self):
        super().__init__()

        # 📁 Yapılandırma ve durum
        self.config = AppConfig.load_from_file()
        self.open_files = {}  # filepath -> editor mapping

        # 🎨 UI ve bileşenler
        self.setup_ui()
        self.setup_menu()
        self.setup_toolbar()
        self.setup_statusbar()
        self.apply_theme()
        self.load_settings()

        # 🌀 Futuristik cursor sistemi
        self.cursor_manager = CursorManager(self)
        self.cursor_state_manager = CursorStateManager()
        self.cursor_manager.enable_futuristic_cursor()
        self.apply_cursor_styles()

        # 💾 Otomatik kaydetme (gerekirse)
        if self.config.auto_save:
            self.auto_save_timer = QTimer()
            self.auto_save_timer.timeout.connect(self.auto_save_all)
            self.auto_save_timer.start(self.config.auto_save_interval * 1000)

    # ==============================================================================
    # 🖼️ UI YAPILANDIRMA
    # ==============================================================================
    def setup_ui(self):
        """Ana pencere ve düzen yapısını oluşturur."""
        self.setWindowTitle("PhoeniX IDE")
        self.resize(1400, 900)
        if os.path.exists("phoeniXlogo.png"):
            self.setWindowIcon(QIcon("phoeniXlogo.png"))

        # VSCode-style file menu bar at the top
        self.setup_file_menu_bar()

        # Merkezi widget ve ana layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Add file menu bar to layout
        main_layout.addWidget(self.file_menu_bar)

        # Üçlü bölünmüş ana düzen
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(self.main_splitter)

        # ── Sol: Dosya Gezgini
        self.file_explorer = EnhancedFileExplorer()
        self.file_explorer.file_opened.connect(self.open_file)
        self.file_explorer.setMinimumWidth(220)
        self.main_splitter.addWidget(self.file_explorer)

        # ── Orta: Editör + Terminal
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)

        # Editör sekmeleri
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        self.tab_widget.setDocumentMode(True)
        self.tab_widget.setStyleSheet(self.get_tab_stylesheet())
        center_layout.addWidget(self.tab_widget)

        # Terminal (altta sabit)
        self.terminal = CursorTerminalWidget()
        self.terminal.setMaximumHeight(200)
        center_layout.addWidget(self.terminal)

        self.main_splitter.addWidget(center_widget)

        # ── Sağ: AI Sohbet Paneli
        self.chat_panel = EnhancedChatPanel(self.config)
        self.chat_panel.setMinimumWidth(300)
        self.main_splitter.addWidget(self.chat_panel)

        # Bölünmüş görünüm ayarları
        self.main_splitter.setChildrenCollapsible(False)
        self.main_splitter.setSizes([220, 880, 360])
        self.main_splitter.setStretchFactor(0, 0)  # Sabit
        self.main_splitter.setStretchFactor(1, 1)  # Esnek
        self.main_splitter.setStretchFactor(2, 0)  # Sabit

    def setup_file_menu_bar(self):
        """VSCode-style file menu bar with icons in top left."""
        self.file_menu_bar = QToolBar("File Menu")
        self.file_menu_bar.setObjectName("FileMenuBar")  # Fix for saveState warning
        self.file_menu_bar.setMovable(False)
        self.file_menu_bar.setFloatable(False)
        self.file_menu_bar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.file_menu_bar.setStyleSheet(self.get_file_menu_stylesheet())
        
        # File menu items with icons
        self.add_file_menu_action("📄 File", self.show_file_menu)
        self.add_file_menu_action("✏️ Edit", self.show_edit_menu)
        self.add_file_menu_action("👁️ View", self.show_view_menu)
        self.add_file_menu_action("▶️ Run", self.show_run_menu)
        self.add_file_menu_action("🛠️ Tools", self.show_tools_menu)
        self.add_file_menu_action("❓ Help", self.show_help_menu)
        
        # File menu bar only contains menu items, no extra buttons

    def add_file_menu_action(self, text, slot, icon_name=None):
        """Add action to file menu bar."""
        action = QAction(text, self)
        if icon_name:
            action.setIcon(QIcon.fromTheme(icon_name))
        action.triggered.connect(slot)
        self.file_menu_bar.addAction(action)
        return action

    def get_file_menu_stylesheet(self) -> str:
        """File menu bar stylesheet."""
        return """
            QToolBar {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 0, 0, 0.9),
                    stop:0.5 rgba(25, 25, 35, 0.9),
                    stop:1 rgba(0, 0, 0, 0.9));
                border: none;
                border-bottom: 1px solid rgba(176, 224, 230, 0.3);
                padding: 4px 8px;
                spacing: 8px;
            }
            QToolButton {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 4px;
                padding: 6px 12px;
                margin: 2px;
                color: #B0E0E6;
                font-size: 13px;
                font-weight: 500;
            }
            QToolButton:hover {
                background-color: rgba(176, 240, 176, 0.1);
                border: 1px solid rgba(176, 240, 176, 0.3);
                color: #B0F0B0;
            }
            QToolButton:pressed {
                background-color: rgba(0, 255, 255, 0.15);
                border: 1px solid rgba(0, 255, 255, 0.5);
                color: #00FFFF;
            }
        """

    def get_tab_stylesheet(self) -> str:
        """Sekme widget'ı için stil sayfası."""
        return """
            QTabWidget::pane { border: none; }
            QTabBar { background: #0a0a0a; }
            QTabBar::tab {
                background-color: #2d2d2d; color: #d4d4d4; padding: 8px 16px; margin-right: 2px; border: none;
            }
            QTabBar::tab:selected {
                background-color: #252526; color: #ffffff; border-bottom: 2px solid #3794ff;
            }
            QTabBar::tab:hover { background-color: #333333; color: #ffffff; }
        """

    # ==============================================================================
    # 🍽️ MENÜ YAPILANDIRMA
    # ==============================================================================
    def setup_menu(self):
        """Uygulama menülerini oluşturur."""
        menubar = self.menuBar()

        # ── File Menüsü
        file_menu = menubar.addMenu("File")
        self.add_menu_action(file_menu, "New File", "Ctrl+N", self.new_file, "document-new")
        self.add_menu_action(file_menu, "Open File", "Ctrl+O", self.open_file_dialog, "document-open")
        self.add_menu_action(file_menu, "Open Folder", "Ctrl+K", self.open_folder, "folder-open")
        file_menu.addSeparator()
        self.add_menu_action(file_menu, "Save", "Ctrl+S", self.save_current_file, "document-save")
        self.add_menu_action(file_menu, "Save As...", "Ctrl+Shift+S", self.save_as, "document-save-as")
        save_all_action = QAction("Save All", self)
        save_all_action.setShortcut("Ctrl+Alt+S")
        save_all_action.triggered.connect(self.save_all)
        file_menu.addAction(save_all_action)
        file_menu.addSeparator()
        self.add_menu_action(file_menu, "Settings", None, self.show_settings, "preferences-system")
        file_menu.addSeparator()
        self.add_menu_action(file_menu, "Exit", "Ctrl+Q", self.close, "application-exit")

        # ── Edit Menüsü
        edit_menu = menubar.addMenu("Edit")
        self.add_menu_action(edit_menu, "Undo", "Ctrl+Z", self.undo, "edit-undo")
        self.add_menu_action(edit_menu, "Redo", "Ctrl+Y", self.redo, "edit-redo")
        edit_menu.addSeparator()
        self.add_menu_action(edit_menu, "Cut", "Ctrl+X", self.cut, "edit-cut")
        self.add_menu_action(edit_menu, "Copy", "Ctrl+C", self.copy, "edit-copy")
        self.add_menu_action(edit_menu, "Paste", "Ctrl+V", self.paste, "edit-paste")
        edit_menu.addSeparator()
        self.add_menu_action(edit_menu, "Find", "Ctrl+F", self.show_find_dialog, "edit-find")
        self.add_menu_action(edit_menu, "Replace", "Ctrl+H", self.show_replace_dialog, "edit-find-replace")

        # ── View Menüsü
        view_menu = menubar.addMenu("View")
        toggle_explorer = QAction("Toggle Explorer", self)
        toggle_explorer.triggered.connect(self.toggle_explorer)
        view_menu.addAction(toggle_explorer)
        toggle_terminal = QAction("Toggle Terminal", self)
        toggle_terminal.triggered.connect(self.toggle_terminal)
        view_menu.addAction(toggle_terminal)
        toggle_chat = QAction("Toggle AI Chat", self)
        toggle_chat.triggered.connect(self.toggle_chat)
        view_menu.addAction(toggle_chat)
        view_menu.addSeparator()
        self.add_menu_action(view_menu, "Zoom In", "Ctrl++", self.zoom_in, None)
        self.add_menu_action(view_menu, "Zoom Out", "Ctrl+-", self.zoom_out, None)

        # ── Run Menüsü
        run_menu = menubar.addMenu("Run")
        self.add_menu_action(run_menu, "Run Current File", "F5", self.run_current_file, "media-playback-start")
        debug_action = QAction("Debug", self)
        debug_action.setShortcut("F9")
        debug_action.triggered.connect(self.debug_current_file)
        run_menu.addAction(debug_action)

        # ── Tools Menüsü
        tools_menu = menubar.addMenu("Tools")
        format_action = QAction("Format Document", self)
        format_action.setShortcut("Shift+Alt+F")
        format_action.triggered.connect(self.format_document)
        tools_menu.addAction(format_action)

        # ── Help Menüsü
        help_menu = menubar.addMenu("Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        docs_action = QAction("Documentation", self)
        docs_action.triggered.connect(self.open_documentation)
        help_menu.addAction(docs_action)

        # ── Global Kısayollar (Command Palette & Quick Open)
        palette_action = QAction("Command Palette", self)
        palette_action.setShortcut("Ctrl+K")
        palette_action.triggered.connect(self.open_command_palette)
        self.addAction(palette_action)

        quick_open_action = QAction("Quick Open", self)
        quick_open_action.setShortcut("Ctrl+P")
        quick_open_action.triggered.connect(self.open_quick_open)
        self.addAction(quick_open_action)

    # ==============================================================================
    # 📋 FILE MENU BAR METHODS
    # ==============================================================================
    def show_file_menu(self):
        """Show file menu dropdown."""
        # Create a simple context menu for file operations
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("New File", self.new_file)
        menu.addAction("Open File", self.open_file_dialog)
        menu.addAction("Open Folder", self.open_folder)
        menu.addSeparator()
        menu.addAction("Save", self.save_current_file)
        menu.addAction("Save As...", self.save_as)
        menu.addAction("Save All", self.save_all)
        menu.addSeparator()
        menu.addAction("Settings", self.show_settings)
        menu.addSeparator()
        menu.addAction("Exit", self.close)
        
        # Show menu at cursor position
        button = self.sender()
        if button:
            menu.exec(button.mapToGlobal(button.rect().bottomLeft()))

    def show_edit_menu(self):
        """Show edit menu dropdown."""
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("Undo", self.undo)
        menu.addAction("Redo", self.redo)
        menu.addSeparator()
        menu.addAction("Cut", self.cut)
        menu.addAction("Copy", self.copy)
        menu.addAction("Paste", self.paste)
        menu.addSeparator()
        menu.addAction("Find", self.show_find_dialog)
        menu.addAction("Replace", self.show_replace_dialog)
        
        button = self.sender()
        if button:
            menu.exec(button.mapToGlobal(button.rect().bottomLeft()))

    def show_view_menu(self):
        """Show view menu dropdown."""
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("Toggle Explorer", self.toggle_explorer)
        menu.addAction("Toggle Terminal", self.toggle_terminal)
        menu.addAction("Toggle AI Chat", self.toggle_chat)
        menu.addSeparator()
        menu.addAction("Zoom In", self.zoom_in)
        menu.addAction("Zoom Out", self.zoom_out)
        
        button = self.sender()
        if button:
            menu.exec(button.mapToGlobal(button.rect().bottomLeft()))

    def show_run_menu(self):
        """Show run menu dropdown."""
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("Run Current File", self.run_current_file)
        menu.addAction("Debug", self.debug_current_file)
        menu.addAction("Stop", self.stop_execution)
        
        button = self.sender()
        if button:
            menu.exec(button.mapToGlobal(button.rect().bottomLeft()))

    def show_tools_menu(self):
        """Show tools menu dropdown."""
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("Format Document", self.format_document)
        menu.addAction("Command Palette", self.open_command_palette)
        menu.addAction("Quick Open", self.open_quick_open)
        
        button = self.sender()
        if button:
            menu.exec(button.mapToGlobal(button.rect().bottomLeft()))

    def show_help_menu(self):
        """Show help menu dropdown."""
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction("About", self.show_about)
        menu.addAction("Documentation", self.open_documentation)
        
        button = self.sender()
        if button:
            menu.exec(button.mapToGlobal(button.rect().bottomLeft()))

    def add_menu_action(self, menu, text, shortcut, slot, icon_name=None):
        """Menüye bir aksiyon eklemek için yardımcı metot."""
        action = QAction(text, self)
        if icon_name:
            action.setIcon(QIcon.fromTheme(icon_name))
        if shortcut:
            action.setShortcut(shortcut)
        action.triggered.connect(slot)
        menu.addAction(action)

    # ==============================================================================
    # 🛠️ TOOLBAR YAPILANDIRMA
    # ==============================================================================
    def setup_toolbar(self):
        """Ana araç çubuğunu oluşturur."""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setObjectName("MainToolbar")  # Fix for saveState warning
        toolbar.setMovable(False)
        toolbar.setStyleSheet(self.get_toolbar_stylesheet())
        self.addToolBar(toolbar)

        # Toolbar is now minimal - only essential actions
        # Main actions are available through the file menu bar

    def get_toolbar_stylesheet(self) -> str:
        """Toolbar için stil sayfası."""
        return """
            QToolBar { background-color: #1a1a1a; border: none; padding: 5px; }
            QToolButton { background-color: transparent; border: none; padding: 5px; margin: 2px; color: #ffffff; }
            QToolButton:hover { background-color: #333333; }
            QToolButton:pressed { background-color: #555555; }
        """

    # ==============================================================================
    # 📊 STATUSBAR YAPILANDIRMA
    # ==============================================================================
    def setup_statusbar(self):
        """Durum çubuğunu oluşturur."""
        self.statusbar = QStatusBar()
        self.statusbar.setStyleSheet(self.get_statusbar_stylesheet())
        self.setStatusBar(self.statusbar)

        # Durum etiketleri
        self.position_label = QLabel("Ln 1, Col 1")
        self.statusbar.addPermanentWidget(self.position_label)

        self.encoding_label = QLabel("UTF-8")
        self.statusbar.addPermanentWidget(self.encoding_label)

        self.language_label = QLabel("Plain Text")
        self.statusbar.addPermanentWidget(self.language_label)

        self.statusbar.showMessage("Ready")

    def get_statusbar_stylesheet(self) -> str:
        """Statusbar için stil sayfası."""
        return """
            QStatusBar { background-color: #1a1a1a; color: #a0cfff; border-top: 1px solid #333333; }
        """

    # ==============================================================================
    # 🎨 TEMALAR VE STİLLER
    # ==============================================================================
    def apply_theme(self):
        """Uygulama genelinde temayı uygular."""
        base_style = """
            QMainWindow { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(0, 0, 0, 1),
                    stop:0.5 rgba(15, 15, 15, 1),
                    stop:1 rgba(0, 0, 0, 1));
            }
            QWidget { 
                background-color: rgba(15, 15, 15, 0.9); 
                color: #B0E0E6; 
                font-family: 'Cascadia Code', 'Consolas', monospace;
                font-size: 12px;
            }
            QSplitter::handle { 
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(176, 224, 230, 0.2),
                    stop:1 rgba(135, 206, 235, 0.2));
                width: 3px; 
                border-radius: 1px;
            }
            QTabWidget::pane { 
                border: 1px solid rgba(176, 224, 230, 0.3);
                border-radius: 6px;
                background: rgba(0, 0, 0, 0.8);
            }
            QTabBar::tab { 
                background: rgba(25, 25, 35, 0.9);
                color: #B0E0E6;
                border: 1px solid rgba(135, 206, 235, 0.3);
                border-bottom: none;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }
            QTabBar::tab:selected { 
                background: rgba(65, 105, 225, 0.2);
                color: #FFFFFF;
                border-bottom: 2px solid #B0F0B0;
            }
            QTabBar::tab:hover { 
                background: rgba(176, 240, 176, 0.1);
                color: #B0F0B0;
                border-color: rgba(176, 240, 176, 0.5);
            }
            QStatusBar { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 0, 0, 0.9),
                    stop:0.5 rgba(25, 25, 35, 0.9),
                    stop:1 rgba(0, 0, 0, 0.9));
                color: #B0E0E6; 
                border-top: 1px solid rgba(176, 224, 230, 0.3);
                font-size: 11px;
            }
        """
        self.setStyleSheet(base_style)

    def apply_cursor_styles(self):
        """Futuristik cursor stillerini uygular."""
        cursor_stylesheet = CursorStyles.get_complete_stylesheet()
        current_style = self.styleSheet()
        self.setStyleSheet(current_style + cursor_stylesheet)
        self.register_cursor_targets()

    # ==============================================================================
    # 📂 DOSYA İŞLEMLERİ
    # ==============================================================================
    def new_file(self):
        editor = ProfessionalCodeEditor(self.config)
        index = self.tab_widget.addTab(editor, "Untitled")
        self.tab_widget.setCurrentIndex(index)
        self.statusbar.showMessage("New file created")

    def open_file_dialog(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Open File", "", "All Files (*);;Python Files (*.py);;JavaScript Files (*.js);;HTML Files (*.html)"
        )
        if filepath:
            self.open_file(filepath)

    def open_file(self, filepath: str):
        """Dosyayı açar veya zaten açık ise sekmeye geçer."""
        for i in range(self.tab_widget.count()):
            editor = self.tab_widget.widget(i)
            if hasattr(editor, "filepath") and editor.filepath == filepath:
                self.tab_widget.setCurrentIndex(i)
                return

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            editor = ProfessionalCodeEditor(self.config, filepath)
            editor.setText(content)
            editor.filepath = filepath
            filename = os.path.basename(filepath)
            index = self.tab_widget.addTab(editor, filename)
            self.tab_widget.setCurrentIndex(index)
            self.tab_widget.setTabToolTip(index, filepath)
            self.open_files[filepath] = editor
            self.statusbar.showMessage(f"Opened {filename}")
            self.update_language_status(filepath)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open file: {e}\n{traceback.format_exc()}")

    def open_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Open Folder")
        if folder:
            self.file_explorer.load_directory(folder)
            self.statusbar.showMessage(f"Opened folder: {folder}")

    def save_current_file(self):
        current_editor = self.get_current_editor()
        if not current_editor:
            return
        if hasattr(current_editor, "filepath") and current_editor.filepath:
            self.save_file(current_editor, current_editor.filepath)
        else:
            self.save_as()

    def save_as(self):
        current_editor = self.get_current_editor()
        if not current_editor:
            return
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save As", "", "All Files (*);;Python Files (*.py);;JavaScript Files (*.js)"
        )
        if filepath:
            self.save_file(current_editor, filepath)
            current_editor.filepath = filepath
            index = self.tab_widget.currentIndex()
            self.tab_widget.setTabText(index, os.path.basename(filepath))
            self.tab_widget.setTabToolTip(index, filepath)

    def save_file(self, editor: ProfessionalCodeEditor, filepath: str):
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(editor.text())
            self.statusbar.showMessage(f"Saved {os.path.basename(filepath)}")
            index = self.tab_widget.indexOf(editor)
            tab_text = self.tab_widget.tabText(index)
            if tab_text.startswith("*"):
                self.tab_widget.setTabText(index, tab_text[1:])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save file: {e}\n{traceback.format_exc()}")

    def save_all(self):
        for i in range(self.tab_widget.count()):
            editor = self.tab_widget.widget(i)
            if hasattr(editor, "filepath") and editor.filepath:
                self.save_file(editor, editor.filepath)

    def auto_save_all(self):
        for i in range(self.tab_widget.count()):
            editor = self.tab_widget.widget(i)
            if hasattr(editor, "filepath") and editor.filepath:
                if editor.isModified():
                    self.save_file(editor, editor.filepath)

    def close_tab(self, index: int):
        editor = self.tab_widget.widget(index)
        if editor.isModified():
            reply = QMessageBox.question(
                self,
                "Save Changes",
                f"Do you want to save changes to {self.tab_widget.tabText(index)}?",
                QMessageBox.StandardButton.Save
                | QMessageBox.StandardButton.Discard
                | QMessageBox.StandardButton.Cancel,
            )
            if reply == QMessageBox.StandardButton.Save:
                self.save_current_file()
            elif reply == QMessageBox.StandardButton.Cancel:
                return
        if hasattr(editor, "filepath") and editor.filepath in self.open_files:
            del self.open_files[editor.filepath]
        self.tab_widget.removeTab(index)

    # ==============================================================================
    # ✏️ DÜZENLEME İŞLEMLERİ
    # ==============================================================================
    def undo(self):
        editor = self.get_current_editor()
        if editor: editor.undo()

    def redo(self):
        editor = self.get_current_editor()
        if editor: editor.redo()

    def cut(self):
        editor = self.get_current_editor()
        if editor: editor.cut()

    def copy(self):
        editor = self.get_current_editor()
        if editor: editor.copy()

    def paste(self):
        editor = self.get_current_editor()
        if editor: editor.paste()

    # ==============================================================================
    # 👁️ GÖRÜNÜM İŞLEMLERİ
    # ==============================================================================
    def toggle_explorer(self):
        self.file_explorer.setVisible(not self.file_explorer.isVisible())

    def toggle_terminal(self):
        self.terminal.setVisible(not self.terminal.isVisible())

    def toggle_chat(self):
        self.chat_panel.setVisible(not self.chat_panel.isVisible())

    def zoom_in(self):
        editor = self.get_current_editor()
        if editor: editor.zoomIn()

    def zoom_out(self):
        editor = self.get_current_editor()
        if editor: editor.zoomOut()

    # ==============================================================================
    # ▶️ ÇALIŞTIRMA İŞLEMLERİ
    # ==============================================================================
    def run_current_file(self):
        editor = self.get_current_editor()
        if not editor or not hasattr(editor, "filepath"):
            return
        filepath = editor.filepath
        if filepath.endswith('.py'):
            command = f"python \"{filepath}\""
            self.terminal.input.setText(command)
            self.terminal.execute_command()

    def debug_current_file(self):
        self.statusbar.showMessage("Debug functionality coming soon")

    def stop_execution(self):
        self.statusbar.showMessage("Stopped")

    def format_document(self):
        editor = self.get_current_editor()
        if not editor:
            return
        if hasattr(editor, "filepath") and editor.filepath.endswith('.py'):
            try:
                import black
                code = editor.text()
                formatted = black.format_str(code, mode=black.Mode())
                editor.setText(formatted)
                self.statusbar.showMessage("Document formatted")
            except ImportError:
                self.statusbar.showMessage("Black formatter not installed")
            except Exception as e:
                self.statusbar.showMessage(f"Format error: {e}")

    # ==============================================================================
    # 🗨️ DİYALOG & YARDIM İŞLEMLERİ
    # ==============================================================================
    def show_find_dialog(self):
        editor = self.get_current_editor()
        if editor:
            editor.findFirst("", False, False, False, True)

    def show_replace_dialog(self):
        self.statusbar.showMessage("Replace dialog coming soon")

    def show_settings(self):
        self.statusbar.showMessage("Settings dialog coming soon")

    def show_about(self):
        QMessageBox.about(
            self,
            "About Qwen Coder Professional",
            """<h2>PhoeniX IDE</h2>
            <p>Version 1.0.0</p>
            <p>A professional integrated development environment powered by AI.</p>
            <p>Built with PyQt6 and QScintilla</p>
            <p>© 2024 Phoenix Development</p>""",
        )

    def open_documentation(self):
        QDesktopServices.openUrl(QUrl("https://github.com/yourusername/qwen-coder"))

    # ==============================================================================
    # 🌀 KOMUT PALETİ & HIZLI AÇ
    # ==============================================================================
    def open_command_palette(self):
        commands = [
            ("New File", self.new_file),
            ("Open File", self.open_file_dialog),
            ("Open Folder", self.open_folder),
            ("Save", self.save_current_file),
            ("Save All", self.save_all),
            ("Toggle Explorer", self.toggle_explorer),
            ("Toggle Terminal", self.toggle_terminal),
            ("Toggle AI Chat", self.toggle_chat),
            ("Run Current File", self.run_current_file),
            ("Format Document", self.format_document),
        ]
        dlg = CommandPalette(commands, self)
        dlg.exec()

    def open_quick_open(self):
        root = os.getcwd()
        dlg = QuickOpen(root, self.open_file, self)
        dlg.exec()

    # ==============================================================================
    # 🧰 YARDIMCI METOTLAR
    # ==============================================================================
    def get_current_editor(self) -> Optional[ProfessionalCodeEditor]:
        current_widget = self.tab_widget.currentWidget()
        if isinstance(current_widget, ProfessionalCodeEditor):
            return current_widget
        return None

    def get_current_code(self) -> str:
        editor = self.get_current_editor()
        if editor:
            return editor.get_selected_text_or_all()
        return ""

    def on_tab_changed(self, index: int):
        if index >= 0:
            editor = self.tab_widget.widget(index)
            if hasattr(editor, "filepath"):
                self.update_language_status(editor.filepath)
            if isinstance(editor, ProfessionalCodeEditor):
                editor.cursorPositionChanged.connect(self.update_cursor_position)

    def update_cursor_position(self, line: int, col: int):
        self.position_label.setText(f"Ln {line + 1}, Col {col + 1}")

    def update_language_status(self, filepath: str):
        from pathlib import Path
        ext = Path(filepath).suffix.lower()
        languages = {
            '.py': 'Python', '.js': 'JavaScript', '.html': 'HTML', '.css': 'CSS',
            '.json': 'JSON', '.md': 'Markdown', '.cpp': 'C++', '.java': 'Java',
            '.sql': 'SQL', '.xml': 'XML', '.yaml': 'YAML', '.yml': 'YAML', '.sh': 'Shell'
        }
        self.language_label.setText(languages.get(ext, 'Plain Text'))

    def apply_settings(self):
        for i in range(self.tab_widget.count()):
            editor = self.tab_widget.widget(i)
            if isinstance(editor, ProfessionalCodeEditor):
                editor.config = self.config
                editor.setup_editor()
                editor.setup_lexer()

    def load_settings(self):
        settings = QSettings("PhoenixDev", "QwenCoder")
        geometry = settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        state = settings.value("windowState")
        if state:
            self.restoreState(state)
        splitter_state = settings.value("splitterState")
        if splitter_state:
            self.main_splitter.restoreState(splitter_state)

    def save_settings(self):
        settings = QSettings("PhoenixDev", "QwenCoder")
        settings.setValue("geometry", self.saveGeometry())
        settings.setValue("windowState", self.saveState())
        settings.setValue("splitterState", self.main_splitter.saveState())

    def closeEvent(self, event):
        unsaved = []
        for i in range(self.tab_widget.count()):
            editor = self.tab_widget.widget(i)
            if editor.isModified():
                unsaved.append(self.tab_widget.tabText(i))
        if unsaved:
            reply = QMessageBox.question(
                self,
                "Unsaved Changes",
                f"The following files have unsaved changes:\n{', '.join(unsaved)}\n\nDo you want to save them?",
                QMessageBox.StandardButton.SaveAll
                | QMessageBox.StandardButton.Discard
                | QMessageBox.StandardButton.Cancel,
            )
            if reply == QMessageBox.StandardButton.SaveAll:
                self.save_all()
            elif reply == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return
        self.save_settings()
        event.accept()

    # ==============================================================================
    # 🖱️ FUTURİSTİK CURSOR ETKİLEŞİMLERİ
    # ==============================================================================
    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        if hasattr(self, 'cursor_manager'):
            self.cursor_manager.update_cursor_position(event.pos())

    def enterEvent(self, event):
        super().enterEvent(event)
        if hasattr(self, 'cursor_manager'):
            self.cursor_manager.set_cursor_state(CursorTheme.NORMAL)

    def leaveEvent(self, event):
        super().leaveEvent(event)
        if hasattr(self, 'cursor_manager'):
            self.cursor_manager.set_cursor_state(CursorTheme.NORMAL)

    def register_cursor_targets(self):
        """UI elemanlarını cursor etkileşim sistemine kaydeder."""
        if not hasattr(self, 'cursor_state_manager'):
            return

        # Butonlar
        for widget in self.findChildren(QPushButton):
            self.cursor_state_manager.register_hover_target(widget)
            self.cursor_state_manager.register_click_target(widget)

        # Toolbar butonları
        toolbar = self.findChild(QToolBar)
        if toolbar:
            for button in toolbar.findChildren(QPushButton):
                self.setup_widget_cursor_effects(button)

    def setup_widget_cursor_effects(self, widget):
        """Belirli bir widget için cursor efektlerini ayarlar."""
        if hasattr(self, 'cursor_state_manager') and isinstance(widget, QPushButton):
            self.cursor_state_manager.register_hover_target(widget, CursorTheme.HOVER)
            self.cursor_state_manager.register_click_target(widget, CursorTheme.CLICK)