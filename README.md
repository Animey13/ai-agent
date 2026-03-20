# 🧠 AI Coding Agent (Python + Local LLM)

An autonomous AI coding agent built in Python that can **read, write, and execute code**, fix errors automatically, and complete multi-step programming tasks using a local LLM.

---

## 🚀 Features

- 🔧 Tool-based architecture (modular design)
- 🧠 Multi-step reasoning (agent loop)
- 📋 Task planning before execution
- 🔁 Self-healing (auto-debug & retry)
- 💻 CLI interface for real-world usage
- ⚡ Runs locally using Ollama (no API limits)

---

## 🏗️ Architecture


User Input
↓
Planner (breaks task into steps)
↓
Agent Loop (LLM reasoning)
↓
Tool Execution Layer
↓
File System / Python Runtime


---

## 🛠️ Tools Implemented

- `get_files_info()` → List project files  
- `get_file_content()` → Read file content  
- `write_file()` → Modify/create files  
- `run_python_file()` → Execute Python code  

---

## ⚙️ Tech Stack

- Python  
- Ollama (Local LLM runtime)  
- LLaMA 3.2 model  

---

## 📦 Installation

### 1. Clone repository


git clone https://github.com/Animey13/ai-agent.git

cd ai-agent


---

### 2. Setup environment


python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


---

### 3. Install Ollama


curl -fsSL https://ollama.com/install.sh
 | sh
ollama pull llama3.2


---

## ▶️ Usage

### Interactive mode:


python main.py


---

### CLI mode:


python main.py "fix error in hello.py"


---

## 🧪 Example Tasks

- Fix bugs in Python files  
- Create new scripts and run them  
- Debug runtime errors automatically  
- Inspect and modify project code  

---

## 🧠 Example Workflow


User: fix bug in hello.py

Agent:

Reads file

Detects syntax error

Fixes code

Runs file

Verifies output


---

## 📌 Future Improvements

- Web interface (Streamlit / React)
- Better planning agent
- Memory system
- Multi-file reasoning
- Support for other languages

---

## 🤝 Contribution

Feel free to fork and improve this project!

---

## ⭐ Acknowledgment

Inspired by modern AI agent architectures like LangChain, AutoGPT, and Cursor.
