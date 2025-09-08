import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt

from qwen_coder.ui.main_window import ProfessionalQwenCoder

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PhoeniX")
    app.setOrganizationName("PhoeniX")
    app.setStyle("Fusion")

    palette = QPalette()
    
    # PhoeniX Unified Theme - Single dark tech-inspired theme
    # Primary backgrounds - deep blacks and greys
    dark_bg = QColor(15, 15, 15)        # Ultra dark background #0f0f0f
    darker_bg = QColor(0, 0, 0)         # Pure black #000000
    card_bg = QColor(25, 25, 35)        # Dark blue-grey cards #19192
    
    # Accent colors - glowing blues and cyans
    primary_cyan = QColor(176, 224, 230)  # Light blue/cyan #B0E0E6
    sky_blue = QColor(135, 206, 235)      # Sky blue #87CEEB
    royal_blue = QColor(65, 105, 225)     # Royal blue #4169e1
    neon_cyan = QColor(0, 255, 255)       # Neon cyan for highlights
    
    # Text colors
    primary_text = QColor(255, 255, 255)  # Pure white
    secondary_text = primary_cyan         # Cyan for secondary text
    
    # Borders and effects
    border_color = QColor(176, 224, 230, 76)   # Semi-transparent cyan
    highlight_color = QColor(65, 105, 225, 150) # Semi-transparent royal blue
    
    # Apply the futuristic PhoeniX theme
    palette.setColor(QPalette.ColorRole.Window, dark_bg)
    palette.setColor(QPalette.ColorRole.WindowText, primary_text)
    palette.setColor(QPalette.ColorRole.Base, darker_bg)              # Editor/input backgrounds
    palette.setColor(QPalette.ColorRole.AlternateBase, card_bg)       # Alternating row colors
    palette.setColor(QPalette.ColorRole.ToolTipBase, card_bg)         # Tooltip background
    palette.setColor(QPalette.ColorRole.ToolTipText, primary_cyan)    # Tooltip text in cyan
    palette.setColor(QPalette.ColorRole.Text, primary_text)           # Primary text
    palette.setColor(QPalette.ColorRole.Button, card_bg)              # Button background
    palette.setColor(QPalette.ColorRole.ButtonText, secondary_text)   # Button text in cyan
    palette.setColor(QPalette.ColorRole.BrightText, neon_cyan)        # Bright accents
    palette.setColor(QPalette.ColorRole.Link, royal_blue)             # Links in royal blue
    palette.setColor(QPalette.ColorRole.Highlight, highlight_color)   # Selection highlight
    palette.setColor(QPalette.ColorRole.HighlightedText, primary_text) # Selected text
    
    # Additional tech-themed colors for different states
    palette.setColor(QPalette.ColorRole.Light, primary_cyan)          # Light borders
    palette.setColor(QPalette.ColorRole.Midlight, sky_blue)          # Mid-tone accents
    palette.setColor(QPalette.ColorRole.Dark, dark_bg)               # Dark borders
    palette.setColor(QPalette.ColorRole.Mid, card_bg)                # Mid-tone backgrounds
    palette.setColor(QPalette.ColorRole.Shadow, darker_bg)           # Drop shadows
    
    app.setPalette(palette)

    window = ProfessionalQwenCoder()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()