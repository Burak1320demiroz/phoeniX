import requests
from PyQt6.QtCore import QThread, pyqtSignal

from qwen_coder.config.settings import AppConfig


class AIWorker(QThread):
    """Background worker for AI API calls"""
    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    progress_update = pyqtSignal(int)

    def __init__(self, config: AppConfig):
        super().__init__()
        self.config = config
        self.prompt = ""
        self.context = ""

    def set_request(self, prompt: str, context: str = "", use_code_model: bool = False):
        """Set the request parameters"""
        self.prompt = prompt
        self.context = context
        self._use_code_model = use_code_model

    def run(self):
        """Execute AI request in background"""
        try:
            self.progress_update.emit(25)

            full_prompt = self.prompt
            if self.context:
                full_prompt = f"Context:\n```\n{self.context}\n```\n\nRequest: {self.prompt}"

            selected_model = (
                self.config.code_model if getattr(self, "_use_code_model", False) else (self.config.chat_model or self.config.model)
            )
            data = {
                "model": selected_model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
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

            self.progress_update.emit(100)
            self.response_ready.emit(ai_response)

        except requests.exceptions.Timeout:
            self.error_occurred.emit("Request timed out. Please try again.")
        except requests.exceptions.ConnectionError:
            self.error_occurred.emit(
                "Cannot connect to Ollama. Please ensure it's running."
            )
        except Exception as e:
            self.error_occurred.emit(f"Error: {str(e)}")
        finally:
            self.progress_update.emit(0)


