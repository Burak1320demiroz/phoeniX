from PyQt6.QtWidgets import QWidget, QVBoxLayout, QToolButton, QLabel, QButtonGroup, QFrame
from PyQt6.QtGui import QIcon, QPainter, QPixmap, QFont, QPalette
from PyQt6.QtCore import QSize, Qt, pyqtSignal
import os

class ModernSidebarWidget(QWidget):
    """Modern icon-based vertical navigation sidebar with PhoeniX theme."""
    
    # Signals for navigation
    section_changed = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.current_section = "explorer"
        self.setup_ui()
        self.create_custom_icons()
    
    def setup_ui(self):
        self.setFixedWidth(56)
        self.setStyleSheet(self.get_sidebar_styles())
        
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 8)
        layout.setSpacing(0)
        
        # Create button group for exclusive selection
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        
        # Navigation buttons
        self.create_navigation_buttons(layout)
        
        # Spacer
        layout.addStretch(1)
        
        # Bottom section (settings, etc.)
        self.create_bottom_section(layout)
        
        # Set default selection
        self.btn_explorer.setChecked(True)
    
    def create_navigation_buttons(self, layout):
        """Create main navigation buttons"""
        
        # Explorer button
        self.btn_explorer = self.create_sidebar_button(
            "explorer", "📁", "Explorer", 
            "Browse files and folders"
        )
        layout.addWidget(self.btn_explorer)
        
        # Search button  
        self.btn_search = self.create_sidebar_button(
            "search", "🔍", "Search",
            "Search across files"
        )
        layout.addWidget(self.btn_search)
        
        # Source Control (Git)
        self.btn_git = self.create_sidebar_button(
            "git", "🌿", "Source Control",
            "Git version control"
        )
        layout.addWidget(self.btn_git)
        
        # Run & Debug
        self.btn_run = self.create_sidebar_button(
            "run", "▶️", "Run & Debug",
            "Run and debug your code"
        )
        layout.addWidget(self.btn_run)
        
        # Extensions/Plugins
        self.btn_extensions = self.create_sidebar_button(
            "extensions", "🧩", "Extensions",
            "Manage extensions and plugins"
        )
        layout.addWidget(self.btn_extensions)
        
        # Terminal
        self.btn_terminal = self.create_sidebar_button(
            "terminal", "⚡", "Terminal",
            "Integrated terminal"
        )
        layout.addWidget(self.btn_terminal)
        
        # Add separator
        separator = self.create_separator()
        layout.addWidget(separator)
    
    def create_bottom_section(self, layout):
        """Create bottom section with settings and user profile"""
        
        # AI Assistant
        self.btn_ai = self.create_sidebar_button(
            "ai", "🤖", "AI Assistant",
            "AI-powered code assistance"
        )
        layout.addWidget(self.btn_ai)
        
        # Settings
        self.btn_settings = self.create_sidebar_button(
            "settings", "⚙️", "Settings",
            "Application settings and preferences",
            is_bottom=True
        )
        layout.addWidget(self.btn_settings)
        
        # User profile/account
        self.btn_profile = self.create_sidebar_button(
            "profile", "👤", "Profile", 
            "User account and profile",
            is_bottom=True
        )
        layout.addWidget(self.btn_profile)
    
    def create_sidebar_button(self, section_id, icon_text, tooltip, description, is_bottom=False):
        """Create a modern sidebar button with icon and tooltip"""
        btn = QToolButton(self)
        btn.setObjectName(f"sidebar_btn_{section_id}")
        btn.setToolTip(f"{tooltip}\n{description}")
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        btn.setText(icon_text)
        btn.setFont(QFont("Segoe UI Emoji", 16))
        
        # Set size and properties
        btn.setFixedSize(48, 48)
        btn.setIconSize(QSize(24, 24))
        
        # Add to button group
        self.button_group.addButton(btn)
        
        # Connect signal
        btn.clicked.connect(lambda: self.on_section_changed(section_id))
        
        # Apply specific styling for bottom buttons
        if is_bottom:
            btn.setProperty("bottomSection", True)
        
        return btn
    
    def create_separator(self):
        """Create a visual separator line"""
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFixedHeight(1)
        separator.setStyleSheet("""
            QFrame {
                background-color: rgba(176, 224, 230, 0.1);
                border: none;
                margin: 8px 12px;
            }
        """)
        return separator
    
    def on_section_changed(self, section_id):
        """Handle section change"""
        if self.current_section != section_id:
            self.current_section = section_id
            self.section_changed.emit(section_id)
            
            # Visual feedback
            self.animate_selection()
    
    def animate_selection(self):
        """Add subtle animation feedback"""
        # This could be enhanced with QPropertyAnimation
        self.repaint()
    
    def create_custom_icons(self):
        """Create custom icons for better visual consistency"""
        # This method can be expanded to create SVG-based icons
        pass
    
    def get_sidebar_styles(self):
        """Return comprehensive stylesheet for the sidebar"""
        return """
        QWidget {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0d1117, stop:1 #161b22);
            border-right: 1px solid #30363d;
        }
        
        QToolButton {
            background-color: transparent;
            border: none;
            border-radius: 6px;
            margin: 2px 4px;
            padding: 0;
            color: #8b949e;
            font-weight: 500;
        }
        
        QToolButton:hover {
            background-color: rgba(176, 224, 230, 0.08);
            color: #f0f6fc;
            transform: scale(1.02);
        }
        
        QToolButton:checked {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 rgba(88, 166, 255, 0.15),
                stop:1 rgba(176, 224, 230, 0.10));
            color: #58a6ff;
            border-left: 2px solid #58a6ff;
            font-weight: 600;
        }
        
        QToolButton:checked:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 rgba(88, 166, 255, 0.25),
                stop:1 rgba(176, 224, 230, 0.15));
        }
        
        QToolButton:pressed {
            background-color: rgba(176, 224, 230, 0.12);
            transform: scale(0.98);
        }
        
        QToolButton[bottomSection="true"] {
            margin-top: 4px;
        }
        
        QToolButton[bottomSection="true"]:hover {
            background-color: rgba(255, 189, 46, 0.08);
            color: #ffbd2e;
        }
        
        QToolButton[bottomSection="true"]:checked {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 rgba(255, 189, 46, 0.15),
                stop:1 rgba(255, 189, 46, 0.10));
            color: #ffbd2e;
            border-left: 2px solid #ffbd2e;
        }
        
        /* Tooltip styling */
        QToolTip {
            background-color: #21262d;
            color: #f0f6fc;
            border: 1px solid #30363d;
            border-radius: 6px;
            padding: 8px 12px;
            font-size: 12px;
            font-weight: 500;
        }
        """
    
    def set_active_section(self, section_id):
        """Programmatically set the active section"""
        button_map = {
            "explorer": self.btn_explorer,
            "search": self.btn_search,
            "git": self.btn_git,
            "run": self.btn_run,
            "extensions": self.btn_extensions,
            "terminal": self.btn_terminal,
            "ai": self.btn_ai,
            "settings": self.btn_settings,
            "profile": self.btn_profile
        }
        
        if section_id in button_map:
            button_map[section_id].setChecked(True)
            self.current_section = section_id
    
    def get_current_section(self):
        """Get the currently active section"""
        return self.current_section
    
    def add_notification_badge(self, section_id, count=None):
        """Add notification badge to a button"""
        # This could be implemented to show notification badges
        # Similar to VS Code's activity bar badges
        pass
    
    def remove_notification_badge(self, section_id):
        """Remove notification badge from a button"""
        pass

# Usage example and integration helper
class SidebarIntegration:
    """Helper class to integrate sidebar with main application"""
    
    def __init__(self, main_window):
        self.main_window = main_window
        self.sidebar = ModernSidebarWidget()
        self.sidebar.section_changed.connect(self.handle_section_change)
    
    def handle_section_change(self, section_id):
        """Handle sidebar section changes"""
        print(f"Switching to section: {section_id}")
        
        # Example integration with main window
        section_handlers = {
            "explorer": self.show_file_explorer,
            "search": self.show_search_panel,
            "git": self.show_git_panel,
            "run": self.show_run_debug,
            "extensions": self.show_extensions,
            "terminal": self.show_terminal,
            "ai": self.show_ai_assistant,
            "settings": self.show_settings,
            "profile": self.show_profile
        }
        
        handler = section_handlers.get(section_id)
        if handler:
            handler()
    
    def show_file_explorer(self):
        """Show file explorer panel"""
        pass
    
    def show_search_panel(self):
        """Show search panel"""
        pass
    
    def show_git_panel(self):
        """Show git/source control panel"""
        pass
    
    def show_run_debug(self):
        """Show run and debug panel"""
        pass
    
    def show_extensions(self):
        """Show extensions panel"""
        pass
    
    def show_terminal(self):
        """Show terminal panel"""
        pass
    
    def show_ai_assistant(self):
        """Show AI assistant panel"""
        pass
    
    def show_settings(self):
        """Show settings panel"""
        pass
    
    def show_profile(self):
        """Show user profile panel"""
        pass