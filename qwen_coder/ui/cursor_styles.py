"""
PhoeniX Cursor Styles and CSS Integration
Provides theme-aware CSS cursor styles that complement the futuristic cursor system.
Supports both Dark and Light themes with dynamic switching.
"""

from typing import Dict, Optional


# ==============================================================================
# 🎨 TEMALI CSS STİLLER — AÇIK & KARANLIK
# ==============================================================================
class ThemeStyles:
    """Tema bazlı CSS stillerini yönetir — Dark ve Light için ayrılmış."""

    # ── PHOENIX UNIFIED TEMA
    UNIFIED = {
        "base": """
            /* Re-enable cursor for text inputs */
            QLineEdit, QPlainTextEdit, QTextEdit {
                /* Text cursor enabled for inputs */
            }
            
            QScrollBar::handle {
                /* Scroll handle styling */
            }
            
            QSplitter::handle {
                /* Splitter handle styling */
            }
        """,

        "interactive": """
            /* Buttons with futuristic glow */
            QPushButton {
                border: 1px solid rgba(176, 224, 230, 0.3);
                border-radius: 6px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(25, 25, 35, 0.9),
                    stop:1 rgba(15, 15, 15, 0.9));
                color: #B0E0E6;
                padding: 8px 16px;
                font-weight: 500;
            }
            
            QPushButton:hover {
                border: 1px solid rgba(176, 240, 176, 0.6);
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(176, 240, 176, 0.1),
                    stop:1 rgba(25, 25, 35, 0.9));
                color: #B0F0B0;
            }
            
            QPushButton:pressed {
                border: 1px solid rgba(0, 255, 255, 0.8);
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 255, 255, 0.15),
                    stop:1 rgba(15, 15, 15, 0.9));
                color: #00FFFF;
            }
            
            /* Menu items */
            QMenuBar::item:hover, QMenu::item:hover {
                background: rgba(176, 240, 176, 0.15);
                color: #B0F0B0;
                border-radius: 4px;
            }
            
            /* Tabs */
            QTabBar::tab:hover {
                background: rgba(176, 240, 176, 0.1);
                color: #B0F0B0;
                border-bottom: 2px solid #B0F0B0;
            }
            
            /* List items */
            QListWidget::item:hover, QTreeWidget::item:hover {
                background: rgba(176, 240, 176, 0.1);
                color: #B0F0B0;
                border-radius: 4px;
            }
            
            /* Scrollbars */
            QScrollBar::handle:hover {
                background: rgba(176, 240, 176, 0.3);
            }
            
            /* Splitter handles */
            QSplitter::handle:hover {
                background: rgba(176, 240, 176, 0.2);
            }
        """,

        "text_input": """
            /* Text inputs with digital styling */
            QLineEdit, QPlainTextEdit, QTextEdit {
                border: 1px solid rgba(135, 206, 235, 0.4);
                border-radius: 4px;
                background: rgba(0, 0, 0, 0.8);
                color: #B0E0E6;
                padding: 6px;
                selection-background-color: rgba(65, 105, 225, 0.4);
            }
            
            QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus {
                border: 1px solid rgba(176, 224, 230, 0.8);
                background: rgba(0, 0, 0, 0.9);
            }
        """,

        "animations": """
            /* PyQt6 doesn't support CSS animations, keeping for future reference */
        """
    }

    @classmethod
    def get(cls, theme_name: str = "unified") -> Dict[str, str]:
        """PhoeniX unified tema CSS stil setini döndürür."""
        return cls.UNIFIED


# ==============================================================================
# 🖌️ CURSOR STİLLERİ — TEMALI CSS YÖNETİMİ
# ==============================================================================
class CursorStyles:
    """CSS cursor stillerini yönetir. Tema desteği ile dinamik stil sağlar."""

    _current_theme = "unified"

    @classmethod
    def set_theme(cls, theme_name: str = "unified"):
        """Cursor stillerinin temasını ayarlar (PhoeniX unified tema)."""
        cls._current_theme = "unified"

    @classmethod
    def get_complete_stylesheet(cls) -> str:
        """Tam CSS stil sayfasını döndürür (aktif temaya göre)."""
        styles = ThemeStyles.get(cls._current_theme)
        return f"""
        {styles["base"]}
        {styles["interactive"]}
        {styles["text_input"]}
        {styles["animations"]}
        """

    @classmethod
    def get_widget_specific_style(cls, widget_type: str) -> str:
        """Belirli bir widget türü için stil döndürür (tema duyarlı)."""
        styles = ThemeStyles.get(cls._current_theme)

        widget_styles = {
            "button": """
                QPushButton {
                    border: 1px solid rgba(176, 224, 230, 0.3);
                    border-radius: 6px;
                    background: rgba(25, 25, 35, 0.9);
                    color: #B0E0E6;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    border: 1px solid rgba(176, 240, 176, 0.6);
                    background: rgba(176, 240, 176, 0.1);
                    color: #B0F0B0;
                }
            """,

            "input": """
                QLineEdit, QPlainTextEdit {
                    border: 1px solid rgba(135, 206, 235, 0.4);
                    border-radius: 4px;
                    background: rgba(0, 0, 0, 0.8);
                    color: #B0E0E6;
                    padding: 6px;
                }
                QLineEdit:focus, QPlainTextEdit:focus {
                    border: 1px solid rgba(176, 224, 230, 0.8);
                }
            """,

            "list": """
                QListWidget, QTreeWidget {
                    background: rgba(0, 0, 0, 0.8);
                    border: 1px solid rgba(135, 206, 235, 0.3);
                    color: #B0E0E6;
                }
                QListWidget::item:hover, QTreeWidget::item:hover {
                    background: rgba(176, 240, 176, 0.1);
                    color: #B0F0B0;
                }
            """
        }

        # PhoeniX unified tema widget stilleri

        return widget_styles.get(widget_type, "")


# ==============================================================================
# 🧭 CURSOR STATE YÖNETİCİSİ — ETKİLEŞİM İZLEME
# ==============================================================================
class CursorStateManager:
    """UI elemanları üzerindeki cursor durumlarını yönetir (hover, click, vs.)."""

    def __init__(self):
        self.current_state = "normal"
        self.hover_targets: Dict = {}
        self.click_targets: Dict = {}
        self.cursor_manager = None  # Bağlanacak: CursorManager.set_cursor_state

    def set_cursor_manager(self, manager):
        """CursorManager referansını bağlar."""
        self.cursor_manager = manager

    def register_hover_target(self, widget, cursor_state: str = "hover"):
        """Bir widget’ı hover hedefi olarak kaydeder."""
        self.hover_targets[widget] = cursor_state

        # Mevcut event’leri koruyarak genişlet
        original_enter = getattr(widget, "enterEvent", lambda e: None)
        original_leave = getattr(widget, "leaveEvent", lambda e: None)

        def new_enter_event(event):
            original_enter(event)
            self.on_widget_enter(widget, event)

        def new_leave_event(event):
            original_leave(event)
            self.on_widget_leave(widget, event)

        widget.enterEvent = new_enter_event
        widget.leaveEvent = new_leave_event

    def register_click_target(self, widget, cursor_state: str = "click"):
        """Bir widget’ı tıklama hedefi olarak kaydeder."""
        self.click_targets[widget] = cursor_state

        # Mevcut event’leri genişlet
        original_press = getattr(widget, "mousePressEvent", lambda e: None)
        original_release = getattr(widget, "mouseReleaseEvent", lambda e: None)

        def new_press_event(event):
            original_press(event)
            self.on_widget_press(widget, event)

        def new_release_event(event):
            original_release(event)
            self.on_widget_release(widget, event)

        widget.mousePressEvent = new_press_event
        widget.mouseReleaseEvent = new_release_event

    def on_widget_enter(self, widget, event):
        """Widget’a girildiğinde tetiklenir."""
        state = self.hover_targets.get(widget, "hover")
        self.set_cursor_state(state)

    def on_widget_leave(self, widget, event):
        """Widget’tan çıkıldığında tetiklenir."""
        self.set_cursor_state("normal")

    def on_widget_press(self, widget, event):
        """Widget’a tıklandığında tetiklenir."""
        state = self.click_targets.get(widget, "click")
        self.set_cursor_state(state)

    def on_widget_release(self, widget, event):
        """Widget’tan tıklama bırakıldığında tetiklenir."""
        self.set_cursor_state("normal")

    def set_cursor_state(self, state: str):
        """Global cursor durumunu ayarlar."""
        self.current_state = state
        if self.cursor_manager:
            self.cursor_manager.set_cursor_state(state)