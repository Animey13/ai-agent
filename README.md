# AI Coding Agent (Local LLM)

A CLI-based autonomous AI agent built using Python and Ollama.

## Features

- Local LLM (DeepSeek Coder via Ollama)
- Tool-based reasoning with iterative execution
- File system interaction (sandboxed to project directory)
- Python code generation and execution
- Autonomous decision making

## Available Tools

| Tool | Description | Input |
|------|-------------|-------|
| `list_files` | List files in a directory | `{"path": "directory"}` |
| `read_file` | Read file contents | `{"path": "file.py"}` |
| `write_file` | Create or overwrite a file | `{"filename": "path", "content": "..."}` |
| `edit_file` | Edit file by replacing text | `{"filename": "path", "old_string": "...", "new_string": "..."}` |
| `run_python` | Run Python code or file | `{"code": "print(1)"}` or `{"filename": "script.py"}` |

## Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Pull the model
ollama pull deepseek-coder:1.3b
```

## Usage

### CLI Mode

```bash
source venv/bin/activate
python cli.py
```

### Web UI Mode (Streamlit)

```bash
source venv/bin/activate
streamlit run app.py
```

The web UI will open in your browser at `http://localhost:8501`

### Example Commands

```
You: Create a file called hello.py that prints "Hello World"
You: List all files in the current directory
You: Read the contents of core/agent.py
You: Write a Python program that calculates fibonacci of 10
```

## How It Works

1. User provides a task
2. Agent analyzes the task and decides which tool to use
3. Agent calls tools iteratively to complete the task
4. Results are displayed showing both code and output
