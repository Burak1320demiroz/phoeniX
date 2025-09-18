import os
from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextBrowser, QProgressBar, QCheckBox, QPlainTextEdit, QStackedLayout,
    QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, QGraphicsLineItem,
    QDialog, QDialogButtonBox, QTabWidget, QTextEdit, QScrollArea
)
from PyQt6.QtGui import QIcon, QPixmap, QKeySequence, QTextCursor, QShortcut, QPen, QColor
from PyQt6.QtCore import Qt

from qwen_coder.config.settings import AppConfig
from qwen_coder.services.ai_service import AIWorker
from qwen_coder.services.workflow_service import WorkflowService, WorkflowState
from qwen_coder.services.change_applier import ChangeApplier


class DiffPreviewDialog(QDialog):
    """Dialog to show diff preview before applying changes."""
    
    def __init__(self, diff_previews, parent=None):
        super().__init__(parent)
        self.diff_previews = diff_previews
        self.setWindowTitle("AI Code Changes Preview")
        self.setModal(True)
        self.resize(800, 600)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header = QLabel("Review AI-generated code changes:")
        header.setStyleSheet("font-weight: bold; font-size: 14px; margin: 10px;")
        layout.addWidget(header)
        
        # Tab widget for multiple files
        if len(self.diff_previews) > 1:
            self.tab_widget = QTabWidget()
            layout.addWidget(self.tab_widget)
            
            for diff_info in self.diff_previews:
                tab = self._create_diff_tab(diff_info)
                self.tab_widget.addTab(tab, diff_info['file_path'])
        else:
            # Single file - show directly
            diff_info = self.diff_previews[0]
            diff_tab = self._create_diff_tab(diff_info)
            layout.addWidget(diff_tab)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
    def _create_diff_tab(self, diff_info):
        """Create a tab showing diff for a single file."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # File info
        file_label = QLabel(f"File: {diff_info['file_path']} ({diff_info['operation']})")
        file_label.setStyleSheet("font-weight: bold; margin: 5px;")
        layout.addWidget(file_label)
        
        # Diff content
        diff_text = QTextEdit()
        diff_text.setReadOnly(True)
        diff_text.setPlainText(diff_info['diff_text'])
        diff_text.setStyleSheet("""
            QTextEdit {
                font-family: 'Courier New', monospace;
                font-size: 12px;
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #3c3c3c;
            }
        """)
        layout.addWidget(diff_text)
        
        return tab


class EnhancedChatPanel(QWidget):
    """Enhanced AI chat panel with markdown support"""

    def __init__(self, config: AppConfig, file_explorer=None):
        super().__init__()
        self.config = config
        self.ai_worker = AIWorker(config)
        self.workflow_service = WorkflowService(config)
        self.change_applier = ChangeApplier()
        self.file_explorer = file_explorer  # Reference to file explorer
        self.setup_ui()
        self.setup_connections()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        header = QWidget()
        header.setStyleSheet("""
            QWidget { background-color: #000000; padding: 5px; }
        """)
        header_layout = QHBoxLayout(header)

        logo_label = QLabel()
        if os.path.exists("phoeniXlogo.png"):
            pixmap = QPixmap("phoeniXlogo.png").scaled(
                24, 24, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            logo_label.setPixmap(pixmap)

        title_label = QLabel("Assistant Mode:")
        title_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #FFFFFF;")

        model_label = QLabel(f"Models: Chat={self.config.chat_model} | Code={self.config.code_model}")
        model_label.setStyleSheet("color: #FFFFFF; font-size: 11px;")

        header_layout.addWidget(logo_label)
        header_layout.addWidget(title_label)
        header_layout.addWidget(model_label)
        header_layout.addStretch()

        # Removed header action buttons per request
        # self.toggle_visual_btn = QPushButton("Visualize")
        # self.insert_btn = QPushButton("Insert to Editor")
        # self.workflow_btn = QPushButton("Start Workflow")
        # clear_btn = QPushButton("Clear")
        # clear_btn.clicked.connect(self.clear_chat)
        # header_layout.addWidget(self.toggle_visual_btn)
        # header_layout.addWidget(self.insert_btn)
        # header_layout.addWidget(self.workflow_btn)
        # header_layout.addWidget(clear_btn)

        layout.addWidget(header)

        self.stack = QStackedLayout()
        self.chat_history = QTextBrowser()
        self.chat_history.setOpenExternalLinks(True)
        self.chat_history.setStyleSheet(
            """
            QTextBrowser { background-color: #000000; color: #FFFFFF; border: none; padding: 10px; }
            """
        )
        
        # Enable clean text copying (no HTML)
        self.chat_history.setAcceptRichText(False)
        
        # Add context menu for copy operations
        self.chat_history.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.chat_history.customContextMenuRequested.connect(self.show_chat_context_menu)
        self.graph_view = QGraphicsView()
        self.graph_scene = QGraphicsScene(self.graph_view)
        self.graph_view.setScene(self.graph_scene)
        self.graph_view.setStyleSheet("QGraphicsView { background-color: #000000; border: none; }")
        self.stack.addWidget(self.chat_history)
        self.stack.addWidget(self.graph_view)
        layout.addLayout(self.stack)

        # Workflow TODO list
        from PyQt6.QtWidgets import QGroupBox, QListWidget, QDialog, QDialogButtonBox, QVBoxLayout as QVBoxLayoutDialog
        todo_group = QGroupBox("Workflow To-Do")
        todo_group.setStyleSheet(
            "QGroupBox { color: #FFFFFF; border: 1px solid #000000; margin-top: 8px; }"
        )
        todo_layout = QVBoxLayout(todo_group)
        self.todo_list = QListWidget()
        self.todo_list.setStyleSheet("QListWidget { background-color: #000000; color: #FFFFFF; border: none; }")
        todo_layout.addWidget(self.todo_list)
        layout.addWidget(todo_group)
        
        # Confirmation dialog
        self.confirmation_dialog = QDialog(self)
        self.confirmation_dialog.setWindowTitle("Task Confirmation")
        self.confirmation_dialog.setModal(True)
        self.confirmation_dialog.setStyleSheet("""
            QDialog { background-color: #000000; color: #FFFFFF; }
            QLabel { color: #FFFFFF; }
            QPushButton { 
                background-color: #000000; color: #FFFFFF; border: 1px solid #FFFFFF; 
                padding: 8px 16px; border-radius: 4px; min-width: 80px;
            }
            QPushButton:hover { background-color: #000000; }
            QPushButton:pressed { background-color: #000000; }
        """)
        dialog_layout = QVBoxLayout(self.confirmation_dialog)
        self.confirmation_label = QLabel()
        self.confirmation_label.setWordWrap(True)
        self.confirmation_label.setStyleSheet("padding: 10px;")
        dialog_layout.addWidget(self.confirmation_label)
        
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No)
        button_box.accepted.connect(lambda: self.confirm_task(True))
        button_box.rejected.connect(lambda: self.confirm_task(False))
        dialog_layout.addWidget(button_box)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet(
            """
            QProgressBar { border: 1px solid #000000; border-radius: 2px; text-align: center; background-color: #000000; color: #FFFFFF; }
            QProgressBar::chunk { background-color: #FFFFFF; }
            """
        )
        layout.addWidget(self.progress_bar)

        input_widget = QWidget()
        input_layout = QVBoxLayout(input_widget)
        input_layout.setContentsMargins(5, 5, 5, 5)

        context_layout = QHBoxLayout()
        self.include_code_cb = QCheckBox("Include current code")
        self.include_code_cb.setChecked(True)
        context_layout.addWidget(self.include_code_cb)
        context_layout.addStretch()
        input_layout.addLayout(context_layout)

        self.input_field = QPlainTextEdit()
        self.input_field.setMaximumHeight(100)
        self.input_field.setPlaceholderText("Ask a question or describe what you need...")
        self.input_field.setStyleSheet(
            """
            QPlainTextEdit { background-color: #000000; color: #FFFFFF; border: 1px solid #000000; border-radius: 4px; padding: 5px; }
            """
        )
        input_layout.addWidget(self.input_field)

        button_layout = QHBoxLayout()
        self.send_button = QPushButton("Send (Ctrl+Enter)")
        self.code_button = QPushButton("Generate Code")
        self.workflow_send_button = QPushButton("Start Workflow")
        self.send_button.setStyleSheet(
            """
            QPushButton { background-color: #000000; color: #FFFFFF; border: 1px solid #FFFFFF; padding: 8px 16px; border-radius: 4px; }
            QPushButton:hover { background-color: #000000; }
            QPushButton:disabled { background-color: #000000; color: #FFFFFF; opacity: 0.4; }
            """
        )
        self.workflow_send_button.setStyleSheet(
            """
            QPushButton { background-color: #000000; color: #FFFFFF; border: 1px solid #FFFFFF; padding: 8px 16px; border-radius: 4px; }
            QPushButton:hover { background-color: #000000; }
            QPushButton:disabled { background-color: #000000; color: #FFFFFF; opacity: 0.4; }
            """
        )
        button_layout.addStretch()
        button_layout.addWidget(self.workflow_send_button)
        button_layout.addWidget(self.code_button)
        button_layout.addWidget(self.send_button)
        input_layout.addLayout(button_layout)

        layout.addWidget(input_widget)

        shortcut = QShortcut(QKeySequence("Ctrl+Return"), self.input_field)
        shortcut.activated.connect(self.send_message)

    def setup_connections(self):
        self.send_button.clicked.connect(self.send_message)
        self.code_button.clicked.connect(lambda: self.send_message(use_code_model=True))
        self.workflow_send_button.clicked.connect(self.start_workflow)
        # Removed header buttons; no connections needed
        self.ai_worker.response_ready.connect(self.handle_response)
        self.ai_worker.error_occurred.connect(self.handle_error)
        self.ai_worker.progress_update.connect(self.update_progress)
        
        # Workflow service connections
        self.workflow_service.confirmation_requested.connect(self.show_confirmation_dialog)
        self.workflow_service.task_started.connect(self.on_task_started)
        self.workflow_service.task_completed.connect(self.on_task_completed)
        self.workflow_service.error_occurred.connect(self.handle_error)
        self.workflow_service.progress_update.connect(self.update_progress)

    def send_message(self, use_code_model: bool = False):
        prompt = self.input_field.toPlainText().strip()
        if not prompt:
            return
        
        # Build context from multiple sources
        context_parts = []
        
        # Add selected file content if available
        if self.file_explorer and self.file_explorer.selected_file:
            try:
                with open(self.file_explorer.selected_file, 'r', encoding='utf-8') as f:
                    file_content = f.read()
                    context_parts.append(f"Selected file: {self.file_explorer.selected_file}\n```\n{file_content}\n```")
            except Exception as e:
                context_parts.append(f"Could not read selected file {self.file_explorer.selected_file}: {e}")
        
        # Add current editor content if checkbox is checked
        if self.include_code_cb.isChecked():
            main_window = self.window()
            if hasattr(main_window, "get_current_code"):
                editor_content = main_window.get_current_code()
                if editor_content:
                    context_parts.append(f"Current editor content:\n```\n{editor_content}\n```")
        
        context = "\n\n".join(context_parts)
        
        self.append_message("You", prompt, "#569cd6")
        self.input_field.clear()
        self.send_button.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.ai_worker.set_request(prompt, context, use_code_model=use_code_model)
        self.ai_worker.start()

    def handle_response(self, response: str):
        self._last_response = response
        self.append_message("AI", response, "#4ec9b0")
        
        # Check if this is a code generation response
        changes, error = self.change_applier.extract_changes(response)
        if changes and not error:
            # Show diff preview before applying
            self._show_diff_preview(changes)
        else:
            self.send_button.setEnabled(True)
            self.progress_bar.setVisible(False)

    def _show_diff_preview(self, changes):
        """Show diff preview dialog and apply changes if approved."""
        try:
            # Get current working directory
            current_dir = os.getcwd()
            
            # Generate diff previews
            diff_previews = self.change_applier.generate_diff_preview(current_dir, changes)
            
            if not diff_previews:
                self.append_message("Error", "No valid changes to preview", "#f44336")
                self.send_button.setEnabled(True)
                self.progress_bar.setVisible(False)
                return
            
            # Show diff preview dialog
            dialog = DiffPreviewDialog(diff_previews, self)
            result = dialog.exec()
            
            if result == QDialog.DialogCode.Accepted:
                # Apply changes
                applied, errors = self.change_applier.apply_changes(current_dir, changes)
                
                if applied:
                    for msg in applied:
                        self.append_message("Applied", msg, "#4caf50")
                
                if errors:
                    for error in errors:
                        self.append_message("Error", error, "#f44336")
            else:
                self.append_message("Info", "Changes cancelled by user", "#ff9800")
                
        except Exception as e:
            self.append_message("Error", f"Failed to show diff preview: {e}", "#f44336")
        
        self.send_button.setEnabled(True)
        self.progress_bar.setVisible(False)

    def handle_error(self, error: str):
        self.append_message("Error", error, "#f44336")
        self.send_button.setEnabled(True)
        self.progress_bar.setVisible(False)

    def update_progress(self, value: int):
        self.progress_bar.setValue(value)

    def toggle_visualization(self):
        if self.stack.currentIndex() == 0:
            self.build_component_graph()
            self.stack.setCurrentIndex(1)
            self.toggle_visual_btn.setText("Chat")
        else:
            self.stack.setCurrentIndex(0)
            self.toggle_visual_btn.setText("Visualize")

    def build_component_graph(self):
        self.graph_scene.clear()
        center_x = 200
        y_start = 20
        levels = [
            [(center_x, y_start)],
            [(center_x - 120, y_start + 100), (center_x + 120, y_start + 100)],
            [
                (center_x - 180, y_start + 200), (center_x - 60, y_start + 200),
                (center_x + 60, y_start + 200), (center_x + 180, y_start + 200)
            ],
        ]
        node_radius = 18
        neon_blue = QColor(55, 148, 255)
        neon_magenta = QColor(255, 119, 255)
        pen_blue = QPen(neon_blue); pen_blue.setWidth(2)
        pen_mag = QPen(neon_magenta); pen_mag.setWidth(2)

        nodes = []
        for i, lvl in enumerate(levels):
            for (x, y) in lvl:
                ellipse = QGraphicsEllipseItem(x - node_radius, y - node_radius, node_radius * 2, node_radius * 2)
                ellipse.setBrush(QColor(14, 14, 18))
                ellipse.setPen(pen_blue if i % 2 == 0 else pen_mag)
                self.graph_scene.addItem(ellipse)
                nodes.append((i, x, y))

        def find_level(idx):
            return [n for n in nodes if n[0] == idx]
        for parent in find_level(0):
            for child in find_level(1):
                line = QGraphicsLineItem(parent[1], parent[2], child[1], child[2])
                line.setPen(pen_blue); self.graph_scene.addItem(line)
        for parent in find_level(1):
            for child in find_level(2):
                if abs(parent[1] - child[1]) <= 120:
                    line = QGraphicsLineItem(parent[1], parent[2], child[1], child[2])
                    line.setPen(pen_mag); self.graph_scene.addItem(line)

    def insert_to_editor(self):
        text = getattr(self, "_last_response", None)
        if not text:
            return
        main_window = self.window()
        if hasattr(main_window, "get_current_editor"):
            editor = main_window.get_current_editor()
            if editor:
                # Insert at current cursor
                editor.replaceSelectedText("")
                editor.insert(text)

    def append_message(self, sender: str, text: str, color: str = "#d4d4d4"):
        timestamp = datetime.now().strftime("%H:%M")
        html = f"""
        <div style="margin-bottom: 10px;">
            <div style="color: #FFFFFF; font-weight: bold;">
                {sender} <span style="color: #FFFFFF; font-size: 10px;">[{timestamp}]</span>
            </div>
            <div style="margin-top: 5px; white-space: pre-wrap; color: #FFFFFF;">{self.format_code_blocks(text)}</div>
        </div>
        """
        cursor = self.chat_history.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.chat_history.setTextCursor(cursor)
        self.chat_history.insertHtml(html)
        scrollbar = self.chat_history.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def format_code_blocks(self, text: str) -> str:
        import re

        def replace_code_block(match):
            code = match.group(1)
            return (
                '<pre style="background: #000000; padding: 8px; border: 1px solid #FFFFFF; '
                'border-radius: 4px; overflow-x: auto;"><code style="color: #FFFFFF;">'
                + code + "</code></pre>"
            )

        text = re.sub(r"```(.*?)```", replace_code_block, text, flags=re.DOTALL)
        text = re.sub(
            r"`([^`]+)`",
            r'<code style="background-color: #000000; color: #FFFFFF; padding: 2px 4px; border-radius: 2px; border: 1px solid #FFFFFF;">\1</code>',
            text,
        )
        return text

    def clear_chat(self):
        self.chat_history.clear()
    
    def start_workflow(self):
        """Start the Gemma2:2b + Qwen3:4b workflow"""
        prompt = self.input_field.toPlainText().strip()
        if not prompt:
            return
        
        self.append_message("You", f"Workflow Request: {prompt}", "#569cd6")
        self.input_field.clear()
        self.workflow_send_button.setEnabled(False)
        self.progress_bar.setVisible(True)
        
        # Start the workflow
        self.workflow_service.start_task_workflow(prompt)
    
    def show_confirmation_dialog(self, response: str, todo_list_str: str):
        """Show confirmation dialog with Gemma2:2b analysis"""
        self.append_message("Gemma2:2b", response, "#4ec9b0")
        
        # Update todo list
        self.update_todo_list(todo_list_str)
        
        # Show confirmation dialog
        self.confirmation_label.setText(f"Gemma2:2b Analysis:\n\n{response}\n\nDo you want to proceed with this task?")
        self.confirmation_dialog.exec()
    
    def confirm_task(self, confirmed: bool):
        """Handle task confirmation"""
        self.confirmation_dialog.close()
        if confirmed:
            self.append_message("System", "Task confirmed. Qwen3:4b will now execute the task...", "#ffa500")
            self.workflow_service.confirm_task(True)
        else:
            self.append_message("System", "Task cancelled by user.", "#f44336")
            self.workflow_service.confirm_task(False)
            self.workflow_send_button.setEnabled(True)
            self.progress_bar.setVisible(False)
    
    def on_task_started(self, task_description: str):
        """Handle task execution start"""
        self.append_message("System", f"Qwen3:4b is now executing: {task_description}", "#ffa500")
    
    def on_task_completed(self, task_description: str, result: str):
        """Handle task completion"""
        self.append_message("Qwen3:4b", result, "#4ec9b0")
        self.workflow_send_button.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        # Mark all todos as completed
        for i in range(self.todo_list.count()):
            item = self.todo_list.item(i)
            if item:
                item.setText(f"✓ {item.text()}")
                item.setForeground(QColor("#4caf50"))

        # Try to extract and apply file changes from the StarCoder output
        try:
            from os import getcwd
            project_root = getcwd()
            changes, parse_err = self.change_applier.extract_changes(result)
            if parse_err:
                self.append_message("System", f"No structured file changes to apply: {parse_err}", "#ffa500")
                return
            applied, errors = self.change_applier.apply_changes(project_root, changes)
            if applied:
                self.append_message("System", "Applied changes:\n" + "\n".join(applied), "#a5d6a7")
            if errors:
                self.append_message("System", "Errors while applying changes:\n" + "\n".join(errors), "#f44336")
        except Exception as exc:
            self.append_message("System", f"Change apply failed: {exc}", "#f44336")
    
    def update_todo_list(self, todo_list_str: str):
        """Update the todo list widget maintaining order"""
        self.todo_list.clear()
        lines = todo_list_str.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Handle different list formats while preserving order
            if line.startswith('-') or line.startswith('*'):
                # Bullet points
                description = line[1:].strip()
                if description:
                    self.todo_list.addItem(f"○ {description}")
            elif line[0].isdigit() and '.' in line:
                # Numbered lists (1., 2., etc.)
                parts = line.split('.', 1)
                if len(parts) > 1:
                    description = parts[1].strip()
                    if description:
                        self.todo_list.addItem(f"○ {description}")
            elif line.startswith(('1', '2', '3', '4', '5', '6', '7', '8', '9')):
                # Handle numbered lists without dots
                import re
                match = re.match(r'^(\d+)\s+(.+)', line)
                if match:
                    description = match.group(2).strip()
                    if description:
                        self.todo_list.addItem(f"○ {description}")
    
    def show_chat_context_menu(self, position):
        """Show context menu for chat with copy options."""
        from PyQt6.QtWidgets import QMenu, QApplication
        
        menu = QMenu(self)
        
        # Copy selected text
        copy_selected_action = menu.addAction("Copy Selected")
        copy_selected_action.triggered.connect(self.copy_selected_chat_text)
        
        # Copy all text
        copy_all_action = menu.addAction("Copy All")
        copy_all_action.triggered.connect(self.copy_all_chat_text)
        
        # Clear chat
        menu.addSeparator()
        clear_action = menu.addAction("Clear Chat")
        clear_action.triggered.connect(self.clear_chat)
        
        # Show menu
        menu.exec(self.chat_history.mapToGlobal(position))
    
    def copy_selected_chat_text(self):
        """Copy selected chat text as plain text without HTML formatting."""
        if self.chat_history.textCursor().hasSelection():
            # Get selected text and strip HTML tags
            selected_text = self.chat_history.textCursor().selectedText()
            # Replace paragraph separators with newlines
            clean_text = selected_text.replace('\u2029', '\n')
            
            # Copy to clipboard
            from PyQt6.QtWidgets import QApplication
            clipboard = QApplication.clipboard()
            clipboard.setText(clean_text)
            return True
        return False
    
    def copy_all_chat_text(self):
        """Copy all chat text as plain text without HTML formatting."""
        # Get all text and strip HTML tags
        all_text = self.chat_history.toPlainText()
        
        # Copy to clipboard
        from PyQt6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(all_text)
        return True
    
    def clear_chat(self):
        """Clear chat history."""
        self.chat_history.clear()


