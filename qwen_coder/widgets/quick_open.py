import os
import re
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget, 
    QListWidgetItem, QLabel, QPushButton, QWidget, QFrame,
    QScrollArea, QTabWidget, QCheckBox, QComboBox
)
from PyQt6.QtGui import QFont, QPixmap, QPainter, QColor, QIcon, QKeySequence, QShortcut
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize, QPropertyAnimation, QEasingCurve

class FileIndexer(QThread):
    """Background thread for indexing files"""
    files_indexed = pyqtSignal(list)
    progress_update = pyqtSignal(int, int)
    
    def __init__(self, root_folder: str):
        super().__init__()
        self.root_folder = root_folder
        self.should_stop = False
        
    def run(self):
        """Index files in background"""
        files = []
        total_processed = 0
        
        # Common file extensions with icons
        self.file_types = {
            '.py': '🐍', '.js': '💛', '.ts': '🔷', '.html': '🌐', '.css': '🎨',
            '.json': '📋', '.xml': '📄', '.md': '📝', '.txt': '📄', '.log': '📊',
            '.jpg': '🖼️', '.png': '🖼️', '.svg': '🎯', '.gif': '🎞️',
            '.pdf': '📑', '.doc': '📘', '.xlsx': '📊', '.zip': '🗜️',
            '.cpp': '⚡', '.c': '⚡', '.java': '☕', '.php': '🌐', '.rb': '💎',
            '.go': '🐹', '.rs': '🦀', '.swift': '🍎', '.kt': '📱', '.dart': '🎯'
        }
        
        try:
            for root, dirs, filenames in os.walk(self.root_folder):
                if self.should_stop:
                    break
                    
                # Skip hidden directories and common ignore patterns
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in 
                          ['node_modules', '__pycache__', '.git', '.vscode', 'build', 'dist']]
                
                for filename in filenames:
                    if self.should_stop:
                        break
                        
                    if filename.startswith('.'):
                        continue
                        
                    full_path = os.path.join(root, filename)
                    rel_path = os.path.relpath(full_path, self.root_folder)
                    
                    # Get file info
                    try:
                        stat = os.stat(full_path)
                        file_size = stat.st_size
                        ext = Path(filename).suffix.lower()
                        icon = self.file_types.get(ext, '📄')
                        
                        files.append({
                            'path': rel_path,
                            'name': filename,
                            'size': file_size,
                            'ext': ext,
                            'icon': icon,
                            'dir': os.path.dirname(rel_path)
                        })
                        
                        total_processed += 1
                        if total_processed % 50 == 0:  # Emit progress every 50 files
                            self.progress_update.emit(total_processed, len(files))
                            
                    except (OSError, PermissionError):
                        continue
                        
            files.sort(key=lambda x: (x['name'].lower(), x['path'].lower()))
            self.files_indexed.emit(files)
            
        except Exception as e:
            print(f"Indexing error: {e}")
            self.files_indexed.emit([])
    
    def stop(self):
        """Stop indexing"""
        self.should_stop = True

class SmartFileItem(QListWidgetItem):
    """Custom list item with file information"""
    
    def __init__(self, file_info: Dict, parent=None):
        super().__init__(parent)
        self.file_info = file_info
        self.setup_item()
    
    def setup_item(self):
        """Setup item display"""
        name = self.file_info['name']
        path = self.file_info['path']
        icon = self.file_info['icon']
        size = self.file_info['size']
        
        # Format file size
        if size < 1024:
            size_str = f"{size}B"
        elif size < 1024 * 1024:
            size_str = f"{size // 1024}KB"
        else:
            size_str = f"{size // (1024 * 1024)}MB"
        
        # Create display text
        display_text = f"{icon} {name}"
        self.setText(display_text)
        
        # Set tooltip with full info
        tooltip = f"""
<b>{name}</b><br>
Path: {path}<br>
Size: {size_str}<br>
Type: {self.file_info['ext'].upper()[1:] if self.file_info['ext'] else 'File'}
"""
        self.setToolTip(tooltip)
        
        # Store original text for searching
        self.search_text = f"{name} {path}".lower()

class ModernQuickOpen(QDialog):
    """Modern, feature-rich quick-open dialog with fuzzy search and file preview"""
    
    def __init__(self, root_folder: str, open_file_cb, parent=None):
        super().__init__(parent)
        self.root_folder = root_folder
        self.open_file_cb = open_file_cb
        self.all_files: List[Dict] = []
        self.filtered_files: List[Dict] = []
        self.current_filter = ""
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self.perform_search)
        
        self.setup_ui()
        self.setup_shortcuts()
        self.start_indexing()
        
    def setup_ui(self):
        """Setup the user interface"""
        self.setWindowTitle("🔍 Quick Open - PhoeniX")
        self.setModal(True)
        self.resize(800, 600)
        self.setStyleSheet(self.get_styles())
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Content area
        content_widget = self.create_content_area()
        main_layout.addWidget(content_widget)
        
        # Footer
        footer = self.create_footer()
        main_layout.addWidget(footer)
    
    def create_header(self):
        """Create dialog header with search input"""
        header = QWidget()
        header.setObjectName("header")
        header.setFixedHeight(80)
        
        layout = QVBoxLayout(header)
        layout.setContentsMargins(24, 16, 24, 16)
        
        # Title
        title = QLabel("🚀 Quick Open")
        title.setObjectName("title")
        title.setFont(QFont("Inter", 18, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Search input container
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(0, 8, 0, 0)
        
        # Search input
        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setPlaceholderText("🔍 Type to search files... (supports fuzzy matching)")
        self.search_input.setFont(QFont("JetBrains Mono", 11))
        self.search_input.textChanged.connect(self.on_search_text_changed)
        search_layout.addWidget(self.search_input)
        
        # Filter options
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All Files", "Python", "JavaScript", "Web", "Images", "Documents"])
        self.filter_combo.currentTextChanged.connect(self.on_filter_changed)
        search_layout.addWidget(self.filter_combo)
        
        layout.addWidget(search_container)
        return header
    
    def create_content_area(self):
        """Create main content area with file list and preview"""
        content = QWidget()
        layout = QHBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Left panel - File list
        left_panel = self.create_file_list_panel()
        layout.addWidget(left_panel, 2)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setObjectName("separator")
        layout.addWidget(separator)
        
        # Right panel - File preview and info
        right_panel = self.create_preview_panel()
        layout.addWidget(right_panel, 1)
        
        return content
    
    def create_file_list_panel(self):
        """Create file list panel"""
        panel = QWidget()
        panel.setObjectName("fileListPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 8, 16)
        
        # Results header
        results_header = QWidget()
        header_layout = QHBoxLayout(results_header)
        header_layout.setContentsMargins(0, 0, 0, 8)
        
        self.results_label = QLabel("📁 Indexing files...")
        self.results_label.setObjectName("resultsLabel")
        header_layout.addWidget(self.results_label)
        
        header_layout.addStretch()
        
        # Quick filters
        self.show_recent = QCheckBox("Recent")
        self.show_recent.stateChanged.connect(self.update_filter)
        header_layout.addWidget(self.show_recent)
        
        layout.addWidget(results_header)
        
        # File list
        self.file_list = QListWidget()
        self.file_list.setObjectName("fileList")
        self.file_list.itemSelectionChanged.connect(self.on_selection_changed)
        self.file_list.itemActivated.connect(self.open_selected_file)
        layout.addWidget(self.file_list)
        
        return panel
    
    def create_preview_panel(self):
        """Create file preview panel"""
        panel = QWidget()
        panel.setObjectName("previewPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 16, 16, 16)
        
        # Preview header
        preview_header = QLabel("📄 File Info")
        preview_header.setObjectName("previewHeader")
        preview_header.setFont(QFont("Inter", 12, QFont.Weight.Bold))
        layout.addWidget(preview_header)
        
        # File info area
        self.file_info = QLabel("Select a file to see details")
        self.file_info.setObjectName("fileInfo")
        self.file_info.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.file_info.setWordWrap(True)
        layout.addWidget(self.file_info)
        
        layout.addStretch()
        
        # Quick actions
        actions_label = QLabel("⚡ Quick Actions")
        actions_label.setFont(QFont("Inter", 10, QFont.Weight.Bold))
        layout.addWidget(actions_label)
        
        self.open_btn = QPushButton("📂 Open File")
        self.open_btn.clicked.connect(self.open_selected_file)
        self.open_btn.setEnabled(False)
        layout.addWidget(self.open_btn)
        
        self.reveal_btn = QPushButton("🔍 Show in Explorer")
        self.reveal_btn.clicked.connect(self.reveal_in_explorer)
        self.reveal_btn.setEnabled(False)
        layout.addWidget(self.reveal_btn)
        
        return panel
    
    def create_footer(self):
        """Create dialog footer with help text"""
        footer = QWidget()
        footer.setObjectName("footer")
        footer.setFixedHeight(40)
        
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(24, 8, 24, 8)
        
        help_text = QLabel("💡 Tips: Use fuzzy search • ↑↓ to navigate • Enter to open • Esc to close")
        help_text.setObjectName("helpText")
        layout.addWidget(help_text)
        
        layout.addStretch()
        
        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)
        
        return footer
    
    def setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        # Escape to close
        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, self.reject)
        
        # Enter to open
        QShortcut(QKeySequence(Qt.Key.Key_Return), self, self.open_selected_file)
        QShortcut(QKeySequence(Qt.Key.Key_Enter), self, self.open_selected_file)
        
        # Navigation
        QShortcut(QKeySequence(Qt.Key.Key_Up), self, self.navigate_up)
        QShortcut(QKeySequence(Qt.Key.Key_Down), self, self.navigate_down)
        
        # Focus search
        QShortcut(QKeySequence("Ctrl+L"), self, self.focus_search)
    
    def start_indexing(self):
        """Start file indexing in background"""
        self.indexer = FileIndexer(self.root_folder)
        self.indexer.files_indexed.connect(self.on_files_indexed)
        self.indexer.progress_update.connect(self.on_indexing_progress)
        self.indexer.start()
    
    def on_files_indexed(self, files: List[Dict]):
        """Handle completion of file indexing"""
        self.all_files = files
        self.filtered_files = files.copy()
        self.update_file_list()
        self.results_label.setText(f"📁 {len(files)} files found")
        self.status_label.setText("Ready")
    
    def on_indexing_progress(self, processed: int, found: int):
        """Handle indexing progress updates"""
        self.status_label.setText(f"Indexing... {processed} processed")
    
    def on_search_text_changed(self, text: str):
        """Handle search text changes with debouncing"""
        self.current_filter = text.strip()
        self.search_timer.stop()
        self.search_timer.start(150)  # 150ms debounce
    
    def perform_search(self):
        """Perform the actual search with fuzzy matching"""
        if not self.current_filter:
            self.filtered_files = self.all_files.copy()
        else:
            self.filtered_files = self.fuzzy_search(self.current_filter, self.all_files)
        
        self.update_file_list()
        
        # Update results count
        count = len(self.filtered_files)
        if self.current_filter:
            self.results_label.setText(f"🔍 {count} matches for '{self.current_filter}'")
        else:
            self.results_label.setText(f"📁 {count} files")
    
    def fuzzy_search(self, query: str, files: List[Dict]) -> List[Dict]:
        """Perform fuzzy search on files"""
        query = query.lower()
        results = []
        
        for file_info in files:
            name = file_info['name'].lower()
            path = file_info['path'].lower()
            
            # Simple fuzzy matching
            score = 0
            
            # Exact name match (highest score)
            if query in name:
                score += 100
            
            # Path match
            if query in path:
                score += 50
            
            # Fuzzy character matching
            if self.fuzzy_match(query, name):
                score += 25
            
            # File extension match
            if query.startswith('.') and file_info['ext'].lower() == query:
                score += 75
            
            if score > 0:
                file_info['score'] = score
                results.append(file_info)
        
        # Sort by score (descending)
        results.sort(key=lambda x: x.get('score', 0), reverse=True)
        return results
    
    def fuzzy_match(self, query: str, text: str) -> bool:
        """Simple fuzzy matching algorithm"""
        query_idx = 0
        for char in text:
            if query_idx < len(query) and char == query[query_idx]:
                query_idx += 1
        return query_idx == len(query)
    
    def on_filter_changed(self, filter_type: str):
        """Handle filter type changes"""
        self.update_filter()
    
    def update_filter(self):
        """Update file filter based on selected options"""
        # This would implement filtering by file type
        self.perform_search()
    
    def update_file_list(self):
        """Update the file list widget"""
        self.file_list.clear()
        
        for file_info in self.filtered_files:
            item = SmartFileItem(file_info)
            self.file_list.addItem(item)
        
        # Select first item if available
        if self.file_list.count() > 0:
            self.file_list.setCurrentRow(0)
    
    def on_selection_changed(self):
        """Handle file selection changes"""
        current_item = self.file_list.currentItem()
        if isinstance(current_item, SmartFileItem):
            self.show_file_info(current_item.file_info)
            self.open_btn.setEnabled(True)
            self.reveal_btn.setEnabled(True)
        else:
            self.file_info.setText("Select a file to see details")
            self.open_btn.setEnabled(False)
            self.reveal_btn.setEnabled(False)
    
    def show_file_info(self, file_info: Dict):
        """Show detailed file information"""
        name = file_info['name']
        path = file_info['path']
        size = file_info['size']
        ext = file_info['ext']
        icon = file_info['icon']
        
        # Format size
        if size < 1024:
            size_str = f"{size} bytes"
        elif size < 1024 * 1024:
            size_str = f"{size / 1024:.1f} KB"
        else:
            size_str = f"{size / (1024 * 1024):.1f} MB"
        
        info_html = f"""
<div style='line-height: 1.4;'>
<h3 style='margin: 0 0 8px 0; color: #58a6ff;'>{icon} {name}</h3>
<p style='margin: 4px 0; color: #8b949e;'><b>Path:</b> {path}</p>
<p style='margin: 4px 0; color: #8b949e;'><b>Size:</b> {size_str}</p>
<p style='margin: 4px 0; color: #8b949e;'><b>Type:</b> {ext.upper()[1:] if ext else 'File'}</p>
</div>
"""
        self.file_info.setText(info_html)
    
    def open_selected_file(self):
        """Open the selected file"""
        current_item = self.file_list.currentItem()
        if isinstance(current_item, SmartFileItem):
            file_path = os.path.join(self.root_folder, current_item.file_info['path'])
            self.accept()
            if self.open_file_cb:
                self.open_file_cb(file_path)
    
    def reveal_in_explorer(self):
        """Reveal file in system explorer"""
        current_item = self.file_list.currentItem()
        if isinstance(current_item, SmartFileItem):
            file_path = os.path.join(self.root_folder, current_item.file_info['path'])
            # Platform-specific reveal
            import subprocess
            import platform
            
            try:
                if platform.system() == "Windows":
                    subprocess.run(["explorer", "/select,", file_path])
                elif platform.system() == "Darwin":  # macOS
                    subprocess.run(["open", "-R", file_path])
                else:  # Linux
                    subprocess.run(["xdg-open", os.path.dirname(file_path)])
            except:
                pass
    
    def navigate_up(self):
        """Navigate up in file list"""
        current_row = self.file_list.currentRow()
        if current_row > 0:
            self.file_list.setCurrentRow(current_row - 1)
    
    def navigate_down(self):
        """Navigate down in file list"""
        current_row = self.file_list.currentRow()
        if current_row < self.file_list.count() - 1:
            self.file_list.setCurrentRow(current_row + 1)
    
    def focus_search(self):
        """Focus the search input"""
        self.search_input.setFocus()
        self.search_input.selectAll()
    
    def closeEvent(self, event):
        """Handle dialog close event"""
        if hasattr(self, 'indexer') and self.indexer.isRunning():
            self.indexer.stop()
            self.indexer.wait(1000)  # Wait up to 1 second
        event.accept()
    
    def get_styles(self):
        """Return comprehensive stylesheet"""
        return """
        QDialog {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0d1117, stop:1 #161b22);
            border: 1px solid #30363d;
            border-radius: 12px;
        }
        
        QWidget#header {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #21262d, stop:1 #1c2128);
            border-radius: 12px 12px 0 0;
            border-bottom: 1px solid #30363d;
        }
        
        QLabel#title {
            color: #f0f6fc;
        }
        
        QLineEdit#searchInput {
            background-color: #21262d;
            border: 2px solid #30363d;
            border-radius: 8px;
            padding: 12px 16px;
            color: #f0f6fc;
            font-size: 13px;
            selection-background-color: #388bfd;
        }
        
        QLineEdit#searchInput:focus {
            border-color: #58a6ff;
            background-color: #1c2128;
        }
        
        QComboBox {
            background-color: #21262d;
            border: 1px solid #30363d;
            border-radius: 6px;
            padding: 8px 12px;
            color: #f0f6fc;
            min-width: 100px;
        }
        
        QComboBox::drop-down {
            border: none;
            width: 20px;
        }
        
        QComboBox::down-arrow {
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 5px solid #8b949e;
        }
        
        QListWidget#fileList {
            background-color: transparent;
            border: none;
            outline: none;
            color: #f0f6fc;
            font-size: 12px;
            selection-background-color: transparent;
        }
        
        QListWidget#fileList::item {
            padding: 8px 12px;
            border-radius: 6px;
            margin: 1px 0;
        }
        
        QListWidget#fileList::item:hover {
            background: rgba(177, 186, 196, 0.06);
        }
        
        QListWidget#fileList::item:selected {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 rgba(88, 166, 255, 0.15),
                stop:1 rgba(176, 224, 230, 0.10));
            color: #58a6ff;
            font-weight: 500;
        }
        
        QLabel#resultsLabel, QLabel#previewHeader {
            color: #8b949e;
            font-weight: 600;
        }
        
        QLabel#fileInfo {
            color: #f0f6fc;
            background-color: #21262d;
            padding: 12px;
            border-radius: 8px;
            border: 1px solid #30363d;
        }
        
        QPushButton {
            background-color: #21262d;
            border: 1px solid #30363d;
            border-radius: 6px;
            padding: 8px 16px;
            color: #f0f6fc;
            font-weight: 500;
        }
        
        QPushButton:hover {
            background-color: #30363d;
            border-color: #58a6ff;
        }
        
        QPushButton:pressed {
            background-color: #1c2128;
        }
        
        QPushButton:disabled {
            background-color: #161b22;
            color: #484f58;
            border-color: #21262d;
        }
        
        QCheckBox {
            color: #8b949e;
            spacing: 6px;
        }
        
        QCheckBox::indicator {
            width: 16px;
            height: 16px;
            border: 1px solid #30363d;
            border-radius: 3px;
            background-color: #21262d;
        }
        
        QCheckBox::indicator:checked {
            background-color: #238636;
            border-color: #238636;
        }
        
        QFrame#separator {
            background-color: #30363d;
            max-width: 1px;
        }
        
        QWidget#footer {
            background: #1c2128;
            border-top: 1px solid #30363d;
            border-radius: 0 0 12px 12px;
        }
        
        QLabel#helpText, QLabel#statusLabel {
            color: #8b949e;
            font-size: 11px;
        }
        
        QScrollBar:vertical {
            background: #21262d;
            width: 12px;
            border-radius: 6px;
            margin: 2px;
        }
        
        QScrollBar::handle:vertical {
            background: #484f58;
            border-radius: 5px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background: #6e7681;
        }
        
        QToolTip {
            background-color: #1c2128;
            color: #f0f6fc;
            border: 1px solid #30363d;
            border-radius: 6px;
            padding: 8px 12px;
            font-size: 11px;
        }
        """

# Convenience alias for backward compatibility
QuickOpen = ModernQuickOpen