"""
PhoeniX Futuristic Cursor Theme System
Implements digital cursor effects with trails and hover interactions
Supports both Dark and Light themes with dynamic color palettes.
"""

from PyQt6.QtWidgets import QWidget, QApplication, QMainWindow
from PyQt6.QtCore import QTimer, QPoint, QPropertyAnimation, QEasingCurve, pyqtSignal, Qt
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor, QRadialGradient
from typing import List, Tuple
import math


# ==============================================================================
# 🎨 RENK TEMALARI — AÇIK & KARANLIK
# ==============================================================================
class ThemeColors:
    """Tema renk paletleri — Açık ve Koyu için ayrılmış."""

    # ── PHOENIX UNIFIED TEMA — Tek tema sistemi
    UNIFIED = {
        "bg": QColor(15, 15, 15),          # #0F0F0F — Arka plan
        "primary": QColor(176, 224, 230),  # #B0E0E6 — Ana vurgu (açık mavi)
        "secondary": QColor(135, 206, 235),# #87CEEB — İkincil (gök mavisi)
        "accent": QColor(176, 240, 176),   # #B0F0B0 — Etkileşim (yeşil)
        "neon": QColor(0, 255, 255),       # #00FFFF — Neon (tıklama)
        "text": QColor(220, 220, 220),     # #DCDCDC — Yazı rengi
        "border": QColor(60, 60, 60),      # #3C3C3C — Kenarlık
    }

    @classmethod
    def get(cls, theme_name: str = "unified"):
        """PhoeniX unified tema renk paletini döndürür."""
        return cls.UNIFIED


# ==============================================================================
# 🌀 DİJİTAL İZ (TRAIL) SINIFI
# ==============================================================================
class DigitalTrail:
    """Represents a single point in the cursor's digital trail"""
    def __init__(self, pos: QPoint, intensity: float = 1.0):
        self.pos = pos
        self.intensity = intensity  # 0.0 to 1.0
        self.age = 0  # frames since creation
        self.max_age = 30  # fade out after 30 frames


# ==============================================================================
# 🖱️ CURSOR TEMASI — DİNAMİK RENK YÖNETİMİ
# ==============================================================================
class CursorTheme:
    """Manages cursor theme colors, states, and dynamic palettes."""

    # ── Cursor Durumları
    NORMAL = "normal"
    HOVER = "hover"
    CLICK = "click"
    TEXT = "text"
    RESIZE = "resize"

    # ── Aktif tema (varsayılan: unified)
    _current_theme = "unified"
    _colors = ThemeColors.get(_current_theme)

    @classmethod
    def set_theme(cls, theme_name: str = "unified"):
        """Cursor temasını ayarlar (PhoeniX unified tema)."""
        cls._current_theme = "unified"
        cls._colors = ThemeColors.get(cls._current_theme)

    @classmethod
    def get_cursor_color(cls, state: str, alpha: int = 255) -> QColor:
        """Duruma göre cursor rengini döndürür."""
        color_map = {
            cls.NORMAL: cls._colors["primary"],
            cls.HOVER: cls._colors["accent"],
            cls.CLICK: cls._colors["neon"],
            cls.TEXT: cls._colors["secondary"],
            cls.RESIZE: cls._colors["primary"],
        }
        color = color_map.get(state, cls._colors["primary"])
        color = QColor(color)  # Kopya oluştur
        color.setAlpha(alpha)
        return color

    @classmethod
    def get_bg_color(cls) -> QColor:
        """Arka plan rengini döndürür."""
        return cls._colors["bg"]

    @classmethod
    def get_text_color(cls) -> QColor:
        """Yazı rengini döndürür."""
        return cls._colors["text"]


# ==============================================================================
# ✨ FUTURİSTİK CURSOR WİDGET — GÖRSEL EFEKTLER
# ==============================================================================
class FuturisticCursorWidget(QWidget):
    """Overlay widget that renders futuristic cursor effects"""

    cursor_state_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # ── İz sistemi
        self.trails: List[DigitalTrail] = []
        self.max_trails = 20
        self.last_pos = QPoint(0, 0)

        # ── Cursor durumu
        self.current_state = CursorTheme.NORMAL
        self.hover_intensity = 0.0
        self.click_intensity = 0.0

        # ── Animasyon zamanlayıcıları
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_effects)
        self.animation_timer.start(16)  # ~60 FPS

        self.hover_timer = QTimer()
        self.hover_timer.timeout.connect(self.check_hover_state)
        self.hover_timer.start(50)  # ~20 FPS

    def update_cursor_position(self, pos: QPoint):
        """Cursor pozisyonunu günceller ve yeni iz ekler."""
        if pos != self.last_pos:
            trail = DigitalTrail(pos, 1.0)
            self.trails.append(trail)
            if len(self.trails) > self.max_trails:
                self.trails.pop(0)
            self.last_pos = pos
            self.update()

    def set_cursor_state(self, state: str):
        """Cursor durumunu ayarlar ve efekt tetikler."""
        if self.current_state != state:
            self.current_state = state
            self.cursor_state_changed.emit(state)
            if state == CursorTheme.HOVER:
                self.hover_intensity = 1.0
            elif state == CursorTheme.CLICK:
                self.click_intensity = 1.0

    def check_hover_state(self):
        """Hover durumunu kontrol eder (şimdilik pasif)."""
        pass

    def update_effects(self):
        """Animasyon efektlerini ve izleri günceller."""
        # İzlere yaş ekle
        for trail in self.trails[:]:
            trail.age += 1
            trail.intensity = max(0.0, 1.0 - (trail.age / trail.max_age))
            if trail.intensity <= 0:
                self.trails.remove(trail)

        # Hover yoğunluğunu azalt
        self.hover_intensity = max(0.0, self.hover_intensity - 0.05)

        # Click yoğunluğunu azalt
        self.click_intensity = max(0.0, self.click_intensity - 0.1)

        self.update()

    def paintEvent(self, event):
        """Futuristik cursor efektlerini çizer."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self.last_pos != QPoint(0, 0):
            self.draw_digital_trails(painter)
            self.draw_cursor_glow(painter)
            if self.hover_intensity > 0:
                self.draw_hover_effect(painter)
            if self.click_intensity > 0:
                self.draw_click_effect(painter)

    def draw_digital_trails(self, painter: QPainter):
        """Cursor arkasındaki dijital izleri çizer."""
        for trail in self.trails:
            if trail.intensity <= 0:
                continue

            gradient = QRadialGradient(float(trail.pos.x()), float(trail.pos.y()), 8.0)
            color = CursorTheme.get_cursor_color(self.current_state)
            color.setAlpha(int(trail.intensity * 150))
            gradient.setColorAt(0, color)
            gradient.setColorAt(1, QColor(0, 0, 0, 0))

            painter.setBrush(QBrush(gradient))
            painter.setPen(Qt.PenStyle.NoPen)
            radius = int(3 + trail.intensity * 5)
            painter.drawEllipse(trail.pos, radius, radius)

    def draw_cursor_glow(self, painter: QPainter):
        """Ana cursor ışık efektini çizer."""
        # Dış ışınma
        outer_gradient = QRadialGradient(float(self.last_pos.x()), float(self.last_pos.y()), 20.0)
        outer_color = CursorTheme.get_cursor_color(self.current_state)
        outer_color.setAlpha(50)
        outer_gradient.setColorAt(0, outer_color)
        outer_gradient.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(outer_gradient))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(self.last_pos, 20, 20)

        # İç çekirdek
        inner_gradient = QRadialGradient(float(self.last_pos.x()), float(self.last_pos.y()), 8.0)
        inner_color = CursorTheme.get_cursor_color(self.current_state)
        inner_color.setAlpha(200)
        inner_gradient.setColorAt(0, inner_color)
        inner_gradient.setColorAt(1, QColor(0, 0, 0, 100))
        painter.setBrush(QBrush(inner_gradient))
        painter.drawEllipse(self.last_pos, 8, 8)

    def draw_hover_effect(self, painter: QPainter):
        """Hover etkileşim efektini çizer."""
        radius = int(15 + math.sin(self.hover_intensity * math.pi * 4) * 5)
        color = CursorTheme.get_cursor_color(CursorTheme.HOVER)
        color.setAlpha(int(self.hover_intensity * 100))
        pen = QPen(color, 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(self.last_pos, radius, radius)

    def draw_click_effect(self, painter: QPainter):
        """Click etkileşim efektini çizer."""
        radius = int((1.0 - self.click_intensity) * 30)
        color = CursorTheme.get_cursor_color(CursorTheme.CLICK)
        color.setAlpha(int(self.click_intensity * 200))
        pen = QPen(color, 3)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(self.last_pos, radius, radius)


# ==============================================================================
# 🧭 CURSOR YÖNETİCİSİ — UYGULAMA ENTEGRASYONU
# ==============================================================================
class CursorManager:
    """Manages cursor theme integration with PhoeniX IDE"""

    def __init__(self, main_window):
        self.main_window = main_window
        self.cursor_widget = None
        self.mouse_tracking_enabled = False
        self._current_theme = "unified"  # PhoeniX unified tema

    def set_theme(self, theme_name: str = "unified"):
        """Cursor temasını ayarlar (PhoeniX unified tema)."""
        self._current_theme = "unified"
        CursorTheme.set_theme(self._current_theme)
        if self.cursor_widget:
            self.cursor_widget.update()  # Yeniden çiz

    def enable_futuristic_cursor(self):
        """Futuristik cursor sistemini etkinleştirir."""
        if not self.cursor_widget:
            self.cursor_widget = FuturisticCursorWidget(self.main_window)
            self.cursor_widget.resize(self.main_window.size())
            self.cursor_widget.show()

        self.main_window.setMouseTracking(True)
        self.mouse_tracking_enabled = True
        self.main_window.resizeEvent = self._on_window_resize

    def disable_futuristic_cursor(self):
        """Futuristik cursor sistemini devre dışı bırakır."""
        if self.cursor_widget:
            self.cursor_widget.hide()
            self.cursor_widget = None
        self.main_window.setMouseTracking(False)
        self.mouse_tracking_enabled = False

    def update_cursor_position(self, pos: QPoint):
        """Cursor pozisyonunu günceller."""
        if self.cursor_widget:
            self.cursor_widget.update_cursor_position(pos)

    def set_cursor_state(self, state: str):
        """Cursor durumunu ayarlar."""
        if self.cursor_widget:
            self.cursor_widget.set_cursor_state(state)

    def _on_window_resize(self, event):
        """Pencere yeniden boyutlandırıldığında cursor widget'ı da yeniden boyutlandırır."""
        if self.cursor_widget:
            self.cursor_widget.resize(event.size())
        # Orjinal resize event’i tetikle
        QMainWindow.resizeEvent(self.main_window, event)