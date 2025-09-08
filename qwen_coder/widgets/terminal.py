import subprocess
import os
import platform
from pathlib import Path
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit, QLabel, QPushButton
from PyQt6.QtGui import QFont, QTextCursor, QIcon, QPixmap, QPainter, QColor
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSize

class CommandWorker(QThread):
    """Background thread for executing commands"""
    output_ready = pyqtSignal(str, str)  # stdout, stderr
    finished = pyqtSignal(int)  # exit code
    
    def __init__(self, command, cwd):
        super().__init__()
        self.command = command
        self.cwd = cwd
        self.process = None
    
    def run(self):
        try:
            self.process = subprocess.Popen(
                self.command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=self.cwd,
                universal_newlines=True
            )
            
            stdout, stderr = self.process.communicate()
            self.output_ready.emit(stdout, stderr)
            self.finished.emit(self.process.returncode)
            
        except Exception as e:
            self.output_ready.emit("", str(e))
            self.finished.emit(-1)

class CursorTerminalWidget(QWidget):
    """Cursor-inspired terminal widget with modern features"""

    def __init__(self):
        super().__init__()
        self.current_dir = str(Path.home())
        self.command_history = []
        self.history_index = -1
        self.setup_ui()
        self.setup_cursor_timer()
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(0)
        
        # Terminal header with controls
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Terminal output area
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("JetBrains Mono", 11))
        
        # Cursor-like terminal styling (minimalist black/white)
        self.output.setStyleSheet("""
            QTextEdit {
                background: #000000;
                color: #FFFFFF;
                border: 1px solid #000000;
                border-radius: 8px;
                padding: 12px;
                font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
                line-height: 1.4;
            }
            QScrollBar:vertical {
                background: #000000;
                width: 12px;
                border-radius: 6px;
                margin: 2px;
            }
            QScrollBar::handle:vertical {
                background: #FFFFFF;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #FFFFFF;
            }
        """)
        
        main_layout.addWidget(self.output)
        
        # Command input area
        input_container = self.create_input_area()
        main_layout.addWidget(input_container)
        
        # Welcome message
        self.show_welcome_message()
    
    def create_header(self):
        """Create terminal header with controls"""
        header = QWidget()
        header.setFixedHeight(40)
        header.setStyleSheet("""
            QWidget {
                background: #000000;
                border: 1px solid #000000;
                border-bottom: none;
                border-radius: 8px 8px 0 0;
            }
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(12, 0, 12, 0)
        
        # Terminal controls (traffic lights)
        controls = QWidget()
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(6)
        
        for color in ['#ff5f56', '#ffbd2e', '#27ca3f']:
            dot = QPushButton()
            dot.setFixedSize(12, 12)
            dot.setStyleSheet(f"""
                QPushButton {{
                    background: {color};
                    border: none;
                    border-radius: 6px;
                }}
                QPushButton:hover {{
                    background: {color};
                    opacity: 0.8;
                }}
            """)
            controls_layout.addWidget(dot)
        
        layout.addWidget(controls)
        
        # Terminal title
        title = QLabel("PhoeniX Terminal")
        title.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-weight: 500;
                font-size: 12px;
            }
        """)
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Spacer
        layout.addStretch()
        
        return header
    
    def create_input_area(self):
        """Create command input area with prompt"""
        container = QWidget()
        container.setStyleSheet("""
            QWidget {
                background: #000000;
                border: 1px solid #000000;
                border-top: none;
                border-radius: 0 0 8px 8px;
                padding: 8px;
            }
        """)
        
        layout = QHBoxLayout(container)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)
        
        # Command prompt
        self.prompt_label = QLabel()
        self.update_prompt()
        self.prompt_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-family: 'JetBrains Mono', monospace;
                font-weight: 600;
                font-size: 11px;
            }
        """)
        layout.addWidget(self.prompt_label)
        
        # Command input
        self.input = QLineEdit()
        self.input.setFont(QFont("JetBrains Mono", 11))
        self.input.setStyleSheet("""
            QLineEdit {
                background: transparent;
                color: #FFFFFF;
                border: none;
                font-family: 'JetBrains Mono', monospace;
                padding: 4px 0;
                selection-background-color: #FFFFFF;
                selection-color: #000000;
            }
        """)
        self.input.setPlaceholderText("Type a command...")
        self.input.returnPressed.connect(self.execute_command)
        self.input.installEventFilter(self)
        layout.addWidget(self.input)
        
        return container
    
    def update_prompt(self):
        """Update command prompt with current directory"""
        user = os.getenv('USERNAME', os.getenv('USER', 'user'))
        hostname = platform.node() or 'localhost'
        current_path = Path(self.current_dir).name or '/'
        
        self.prompt_label.setText(f"┌─[{user}@{hostname}]─[{current_path}]")
    
    def setup_cursor_timer(self):
        """Setup blinking cursor effect"""
        self.cursor_visible = True
        self.cursor_timer = QTimer()
        self.cursor_timer.timeout.connect(self.toggle_cursor)
        self.cursor_timer.start(530)  # Cursor blink rate
    
    def toggle_cursor(self):
        """Toggle cursor visibility for blinking effect"""
        self.cursor_visible = not self.cursor_visible
        if self.input.hasFocus():
            self.update()
    
    def show_welcome_message(self):
        """Display welcome message"""
        welcome = f"""
<div style='color: #FFFFFF; font-weight: bold; margin-bottom: 8px;'>
Welcome to PhoeniX Terminal
</div>
<div style='color: #FFFFFF; margin-bottom: 16px;'>
Terminal initialized • Working directory: <span style='color: #FFFFFF;'>{self.current_dir}</span>
</div>
<div style='color: #FFFFFF;'>
Ready for commands...
</div>
"""
        self.output.append(welcome)
    
    def execute_command(self):
        """Execute command in background thread"""
        command = self.input.text().strip()
        if not command:
            return
        
        # Add to history
        if command not in self.command_history:
            self.command_history.append(command)
        self.history_index = -1
        
        # Handle built-in commands
        if self.handle_builtin_commands(command):
            self.input.clear()
            return
        
        # Display command with prompt
        self.display_command(command)
        self.input.clear()
        
        # Execute command in background
        self.worker = CommandWorker(command, self.current_dir)
        self.worker.output_ready.connect(self.handle_output)
        self.worker.finished.connect(self.command_finished)
        self.worker.start()
    
    def handle_builtin_commands(self, command):
        """Handle built-in terminal commands"""
        parts = command.split()
        if not parts:
            return False
        
        cmd = parts[0].lower()
        
        if cmd == 'clear':
            self.output.clear()
            self.show_welcome_message()
            return True
        elif cmd == 'cd':
            if len(parts) > 1:
                try:
                    new_path = os.path.expanduser(parts[1])
                    if os.path.isdir(new_path):
                        self.current_dir = os.path.abspath(new_path)
                        self.update_prompt()
                        self.output.append(f"<div style='color: #7ee787;'>Changed directory to: {self.current_dir}</div>")
                    else:
                        self.output.append(f"<div style='color: #f85149;'>Directory not found: {parts[1]}</div>")
                except Exception as e:
                    self.output.append(f"<div style='color: #f85149;'>Error: {e}</div>")
            else:
                self.current_dir = str(Path.home())
                self.update_prompt()
                self.output.append(f"<div style='color: #7ee787;'>Changed directory to: {self.current_dir}</div>")
            return True
        elif cmd in ['exit', 'quit']:
            self.output.append("<div style='color: #ffa657;'>Terminal session ended.</div>")
            return True
        
        return False
    
    def display_command(self, command):
        """Display executed command with styling"""
        user = os.getenv('USERNAME', os.getenv('USER', 'user'))
        hostname = platform.node() or 'localhost'
        current_path = Path(self.current_dir).name or '/'
        
        prompt_html = f"""
<div style='margin: 8px 0; font-family: "JetBrains Mono", monospace;'>
<span style='color: #B0E0E6; font-weight: bold;'>┌─[{user}@{hostname}]─[{current_path}]</span><br>
<span style='color: #B0E0E6; font-weight: bold;'>└─$ </span><span style='color: #f0f6fc;'>{command}</span>
</div>
"""
        self.output.append(prompt_html)
    
    def handle_output(self, stdout, stderr):
        """Handle command output"""
        if stdout:
            formatted_stdout = stdout.replace('\n', '<br>').replace(' ', '&nbsp;')
            self.output.append(f"<div style='color: #FFFFFF; font-family: monospace;'>{formatted_stdout}</div>")
        
        if stderr:
            formatted_stderr = stderr.replace('\n', '<br>').replace(' ', '&nbsp;')
            self.output.append(f"<div style='color: #FFFFFF; font-family: monospace;'>⚠️ {formatted_stderr}</div>")
    
    def command_finished(self, exit_code):
        """Handle command completion"""
        if exit_code == 0:
            status_color = "#FFFFFF"  # Green
            status_icon = "✓"
        else:
            status_color = "#FFFFFF"  # Red
            status_icon = "✗"
        
        self.output.append(f"""
<div style='color: {status_color}; font-size: 10px; margin: 4px 0;'>
{status_icon} Process completed with exit code: {exit_code}
</div>
""")
        
        # Auto-scroll to bottom
        cursor = self.output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.output.setTextCursor(cursor)
    
    def eventFilter(self, obj, event):
        """Handle key events for command history"""
        if obj == self.input and event.type() == event.Type.KeyPress:
            key = event.key()
            
            if key == Qt.Key.Key_Up:
                if self.command_history and self.history_index < len(self.command_history) - 1:
                    self.history_index += 1
                    self.input.setText(self.command_history[-(self.history_index + 1)])
                return True
            elif key == Qt.Key.Key_Down:
                if self.history_index > 0:
                    self.history_index -= 1
                    self.input.setText(self.command_history[-(self.history_index + 1)])
                elif self.history_index == 0:
                    self.history_index = -1
                    self.input.clear()
                return True
            elif key == Qt.Key.Key_Tab:
                # Simple tab completion (can be expanded)
                current_text = self.input.text()
                if current_text and not current_text.endswith(' '):
                    # Basic file completion
                    self.handle_tab_completion(current_text)
                return True
        
        return super().eventFilter(obj, event)
    
    def handle_tab_completion(self, text):
        """Basic tab completion for files/directories"""
        try:
            parts = text.split()
            if parts:
                last_part = parts[-1]
                dir_path = os.path.dirname(last_part) or self.current_dir
                basename = os.path.basename(last_part)
                
                if os.path.isdir(dir_path):
                    matches = []
                    for item in os.listdir(dir_path):
                        if item.startswith(basename):
                            matches.append(item)
                    
                    if len(matches) == 1:
                        # Single match - complete it
                        completed = os.path.join(os.path.dirname(last_part), matches[0])
                        parts[-1] = completed
                        self.input.setText(' '.join(parts))
                    elif len(matches) > 1:
                        # Multiple matches - show them
                        self.output.append(f"<div style='color: #FFFFFF;'>Possible completions: {', '.join(matches)}</div>")
        except:
            pass