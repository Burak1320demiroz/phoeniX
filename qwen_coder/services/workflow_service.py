import requests
from PyQt6.QtCore import QThread, pyqtSignal, QObject
from typing import List, Dict, Optional
from enum import Enum

from qwen_coder.config.settings import AppConfig


class WorkflowState(Enum):
    IDLE = "idle"
    WAITING_CONFIRMATION = "waiting_confirmation"
    EXECUTING = "executing"
    COMPLETED = "completed"


class TaskItem:
    def __init__(self, description: str, status: str = "pending"):
        self.description = description
        self.status = status  # pending, in_progress, completed, cancelled


class WorkflowService(QObject):
    """Service that manages the Gemma2:2b + Qwen3:4b workflow"""
    
    # Signals
    confirmation_requested = pyqtSignal(str, str)  # task_description, todo_list
    task_started = pyqtSignal(str)  # task_description
    task_completed = pyqtSignal(str, str)  # task_description, result
    error_occurred = pyqtSignal(str)
    progress_update = pyqtSignal(int)
    
    def __init__(self, config: AppConfig):
        super().__init__()
        self.config = config
        self.state = WorkflowState.IDLE
        self.current_task = ""
        self.todo_list: List[TaskItem] = []
        self.worker = WorkflowWorker(config)
        self._setup_worker_connections()
    
    def _setup_worker_connections(self):
        """Connect worker signals to service signals"""
        self.worker.confirmation_response.connect(self._handle_confirmation_response)
        self.worker.execution_response.connect(self._handle_execution_response)
        self.worker.error_occurred.connect(self.error_occurred.emit)
        self.worker.progress_update.connect(self.progress_update.emit)
    
    def start_task_workflow(self, user_request: str):
        """Start the workflow: Gemma2:2b analyzes and asks for confirmation"""
        if self.state != WorkflowState.IDLE:
            self.error_occurred.emit("Workflow is already in progress")
            return
        
        self.state = WorkflowState.WAITING_CONFIRMATION
        self.current_task = user_request
        
        # Use Gemma2:2b to analyze the task and create todo list
        self.worker.start_confirmation_phase(user_request)
    
    def confirm_task(self, confirmed: bool):
        """User confirms or rejects the task"""
        if self.state != WorkflowState.WAITING_CONFIRMATION:
            return
        
        if confirmed:
            self.state = WorkflowState.EXECUTING
            self.task_started.emit(self.current_task)
            # Use Qwen3:4b to execute the task
            self.worker.start_execution_phase(self.current_task, self.todo_list)
        else:
            self.state = WorkflowState.IDLE
            self.current_task = ""
            self.todo_list = []
    
    def _handle_confirmation_response(self, response: str, todo_list_str: str):
        """Handle response from Gemma2:2b confirmation phase"""
        if self.state != WorkflowState.WAITING_CONFIRMATION:
            return
        
        # Parse todo list from response
        self.todo_list = self._parse_todo_list(todo_list_str)
        self.confirmation_requested.emit(response, todo_list_str)
    
    def _handle_execution_response(self, response: str):
        """Handle response from Qwen3:4b execution phase"""
        if self.state != WorkflowState.EXECUTING:
            return
        
        self.state = WorkflowState.COMPLETED
        self.task_completed.emit(self.current_task, response)
        
        # Reset for next task
        self.current_task = ""
        self.todo_list = []
        self.state = WorkflowState.IDLE
    
    def _parse_todo_list(self, todo_str: str) -> List[TaskItem]:
        """Parse todo list from string response maintaining order"""
        todos = []
        lines = todo_str.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Handle different list formats while preserving order
            if line.startswith('-') or line.startswith('*'):
                # Bullet points
                description = line[1:].strip()
                if description:
                    todos.append(TaskItem(description))
            elif line[0].isdigit() and '.' in line:
                # Numbered lists (1., 2., etc.)
                parts = line.split('.', 1)
                if len(parts) > 1:
                    description = parts[1].strip()
                    if description:
                        todos.append(TaskItem(description))
            elif line.startswith(('1', '2', '3', '4', '5', '6', '7', '8', '9')):
                # Handle numbered lists without dots
                import re
                match = re.match(r'^(\d+)\s+(.+)', line)
                if match:
                    description = match.group(2).strip()
                    if description:
                        todos.append(TaskItem(description))
        
        return todos
    
    def get_current_todo_list(self) -> List[TaskItem]:
        """Get current todo list"""
        return self.todo_list.copy()
    
    def update_todo_status(self, index: int, status: str):
        """Update status of a specific todo item"""
        if 0 <= index < len(self.todo_list):
            self.todo_list[index].status = status


class WorkflowWorker(QThread):
    """Background worker for workflow operations"""
    
    confirmation_response = pyqtSignal(str, str)  # response, todo_list
    execution_response = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    progress_update = pyqtSignal(int)
    
    def __init__(self, config: AppConfig):
        super().__init__()
        self.config = config
        self.current_phase = None
        self.user_request = ""
        self.todo_list = []
    
    def start_confirmation_phase(self, user_request: str):
        """Start confirmation phase with Gemma2:2b"""
        self.current_phase = "confirmation"
        self.user_request = user_request
        self.start()
    
    def start_execution_phase(self, user_request: str, todo_list: List[TaskItem]):
        """Start execution phase with Qwen3:4b"""
        self.current_phase = "execution"
        self.user_request = user_request
        self.todo_list = todo_list
        self.start()
    
    def run(self):
        """Execute the current phase"""
        try:
            if self.current_phase == "confirmation":
                self._run_confirmation_phase()
            elif self.current_phase == "execution":
                self._run_execution_phase()
        except Exception as e:
            self.error_occurred.emit(f"Workflow error: {str(e)}")
    
    def _run_confirmation_phase(self):
        """Run confirmation phase with Gemma2:2b"""
        self.progress_update.emit(25)
        
        # Create prompt for Gemma2:2b to analyze task and create todo list
        prompt = f"""You are a task analysis assistant. The user has given you this task: "{self.user_request}"

Please:
1. Analyze what the user wants to accomplish
2. Create a detailed todo list of steps needed to complete this task IN ORDER
3. Ask for confirmation: "Is this what you want me to do?"

Format your response as:
ANALYSIS: [Your analysis of what needs to be done]
TODO LIST:
1. [First step to complete]
2. [Second step to complete]
3. [Third step to complete]
4. [Fourth step to complete]
...
CONFIRMATION: Is this what you want me to do?

IMPORTANT: Number the todo items in the correct order they should be executed."""

        data = {
            "model": self.config.chat_model,  # Gemma2:2b
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9,
            },
        }
        
        self.progress_update.emit(50)
        
        response = requests.post(
            self.config.ollama_api_url, json=data, timeout=60
        )
        response.raise_for_status()
        
        self.progress_update.emit(75)
        
        result = response.json()
        ai_response = result.get("response", "")
        
        # Extract todo list from response
        todo_list_str = self._extract_todo_list(ai_response)
        
        self.progress_update.emit(100)
        self.confirmation_response.emit(ai_response, todo_list_str)
    
    def _run_execution_phase(self):
        """Run execution phase with Qwen3:4b"""
        self.progress_update.emit(25)
        
        # Create todo list string
        todo_str = "\n".join([f"- {todo.description}" for todo in self.todo_list])
        
        # Create prompt for Qwen3:4b to execute the task
        prompt = f"""You are a code execution assistant. The user has confirmed this task: "{self.user_request}"

Here is the todo list to complete IN ORDER:
{todo_str}

Please execute this task step by step, following the todo list in the exact order provided. For each step:
1. Clearly indicate which step you're working on
2. Provide detailed code, explanations, and implementation
3. Show the results of each step before moving to the next

Be thorough and professional in your response. Follow the todo list order strictly.

When proposing file changes, you MUST include a structured JSON block so the app can safely apply them. Use this exact fenced format:

```json FILE_CHANGES
{{
  "changes": [
    {{
      "op": "write",              // write|create|overwrite
      "path": "relative/path/to/file.py",
      "content_b64": "<base64-encoded file content>"
    }}
  ]
}}
```

Notes:
- Use base64 for full file contents.
- Use relative paths inside the project.
- Avoid deletes/renames. Only write/create/overwrite are allowed.
- List ALL files you create or modify.
"""

        data = {
            "model": self.config.code_model,  # Qwen3:4b
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "top_p": 0.9,
            },
        }
        
        self.progress_update.emit(50)
        
        response = requests.post(
            self.config.ollama_api_url, json=data, timeout=120
        )
        response.raise_for_status()
        
        self.progress_update.emit(75)
        
        result = response.json()
        ai_response = result.get("response", "")
        
        self.progress_update.emit(100)
        self.execution_response.emit(ai_response)
    
    def _extract_todo_list(self, response: str) -> str:
        """Extract todo list from Gemma2:2b response maintaining order"""
        lines = response.split('\n')
        todo_lines = []
        in_todo_section = False
        
        for line in lines:
            line = line.strip()
            if 'TODO LIST:' in line.upper() or 'TODO:' in line.upper():
                in_todo_section = True
                continue
            elif in_todo_section:
                # Skip empty lines to avoid indexing errors
                if not line:
                    continue
                # Check for various list formats
                if (line.startswith('-') or line.startswith('*') or 
                    (line[0].isdigit() and '.' in line) or
                    (line[0].isdigit() and ' ' in line)):
                    todo_lines.append(line)
                elif line and not line.startswith(' ') and not line.startswith('\t'):
                    # End of todo section
                    break
        
        return '\n'.join(todo_lines)
