# PhoeniX IDE

![PhoeniX Logo](images/phoenix-logo.png)
*Modern AI-powered development environment logo*

A modern AI-powered IDE built with PyQt6, featuring dual AI models and intelligent workflows.

## Features

- **Dual AI Models**: Gemma2:2b (analysis) + Qwen3:4b (code generation)
- **Smart Workflows**: Task analysis → Confirmation → Auto implementation
- **Natural Language Coding**: Write code using plain English
- **Auto File Changes**: AI outputs applied directly to files


## Installation

### Requirements
- Python 3.8+
- PyQt6
- Ollama

### Quick Start
```bash
# Clone repository
git clone https://github.com/yourusername/phoenix-ide.git
cd phoenix-ide

# Install dependencies
pip install -r requirements.txt

# Install AI models
ollama pull gemma2:2b
ollama pull qwen3:4b

# Run application
python app.py
```

## How It Works

**Two-Stage AI Workflow:**

1. **Analysis Stage** (Gemma2:2b): Analyzes requests and creates todo lists
2. **Implementation Stage** (Qwen3:4b): Executes approved tasks automatically

![AI Workflow](images/ai-workflow.png)
*Visual representation of the dual-stage AI processing workflow*

## Screenshots

### Main Interface
<img src="images/main-interface.png" alt="Main Interface" width="400"/>

*Complete IDE interface with file explorer, editor, and AI chat panel*

### AI Chat Panel
<img src="images/chat-panel.png" alt="Chat Panel" width="400"/>

*AI assistant interface for natural language coding interactions*

<img src="images/chat-panel2.png" alt="Chat Panel 2" width="400"/>

*Extended chat panel showing conversation history and AI responses*

### Integrated Terminal
<img src="images/terminal.png" alt="Terminal" width="600"/>

*Built-in terminal for command execution and project management*

## Configuration

Edit `config.json`:
```json
{
    "ollama_api_url": "http://localhost:11434/api/generate",
    "chat_model": "gemma2:2b",
    "code_model": "qwen3:4b",
    "theme": "dark"
}
```

## Project Structure

```
phoeniX/
├── app.py                    # Main entry point
├── config.json              # Configuration
└── qwen_coder/              # Core application
    ├── services/            # AI and workflow services
    ├── ui/                  # User interface components
    ├── widgets/             # Custom widgets
    └── utils/               # Utilities
```

## Credits

- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - GUI Framework
- [Ollama](https://ollama.ai/) - AI Model Hosting
- [Gemma2](https://huggingface.co/google/gemma-2-2b) - Analysis Model
- [Qwen3](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) - Code Generation Model

## Project Links

- **Official Website**: [burakdemiroz.com.tr](https://www.burakdemiroz.com.tr/) - Developer's portfolio and blog
- **PhoeniX Project Page**: [PhoeniX Project](https://www.burakdemiroz.com.tr/phoeniX/phoeniX.html) - Detailed project information and features

## Contact

**Burak Demiröz**
- Email: burakdemirozis16@gmail.com
- GitHub: [@Burak1320demiroz](https://github.com/Burak1320demiroz)
- Website: [burakdemiroz.com.tr](https://www.burakdemiroz.com.tr/) - Portfolio, blog, and AI/ML projects
- PhoeniX Project: [PhoeniX Development Platform](https://www.burakdemiroz.com.tr/phoeniX/phoeniX.html) - Full-stack web development with AI assistance

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**PhoeniX IDE** - AI-Powered Development Environment