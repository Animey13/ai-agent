import os
import subprocess

# Get the project directory (parent of core/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def safe_path(path):
    """Ensure the path is within the allowed project directory."""
    full_path = os.path.abspath(path)
    if not full_path.startswith(BASE_DIR):
        raise Exception(f"Access denied: Path must be within {BASE_DIR}")
    return full_path


def list_files(data):
    """List files in a directory."""
    try:
        path = data.get("path", ".") if isinstance(data, dict) else data
        filepath = safe_path(path)

        if not os.path.exists(filepath):
            return "ERROR: Path does not exist"

        if not os.path.isdir(filepath):
            return "ERROR: Path is not a directory"

        files = os.listdir(filepath)
        result = []
        for f in sorted(files):
            full = os.path.join(filepath, f)
            if os.path.isdir(full):
                result.append(f"[DIR]  {f}")
            else:
                result.append(f"[FILE] {f}")

        return "\n".join(result) if result else "EMPTY DIRECTORY"

    except Exception as e:
        return f"ERROR: {str(e)}"


def read_file(data):
    """Read contents of a file."""
    try:
        filename = data.get("path", "") if isinstance(data, dict) else data

        if not filename:
            return "ERROR: No file path provided"

        filepath = safe_path(filename)

        if not os.path.exists(filepath):
            return "ERROR: File does not exist"

        if os.path.isdir(filepath):
            return "ERROR: Path is a directory, not a file"

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        return content if content else "EMPTY FILE"

    except Exception as e:
        return f"ERROR: {str(e)}"


def write_file(data):
    """Write content to a file (creates or overwrites)."""
    try:
        if not isinstance(data, dict):
            return "ERROR: Expected dict with 'filename' and 'content' keys"

        filename = data.get("filename", "generated.py")
        content = data.get("content", "")

        if not filename:
            return "ERROR: No filename provided"

        if not content:
            return "ERROR: Empty content"

        filepath = safe_path(filename)

        # Create parent directories if they don't exist
        parent_dir = os.path.dirname(filepath)
        if parent_dir and not os.path.exists(parent_dir):
            os.makedirs(parent_dir)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return f"SUCCESS: File written to {filepath}"

    except Exception as e:
        return f"ERROR: {str(e)}"


def edit_file(data):
    """Edit a file by replacing old_string with new_string."""
    try:
        if not isinstance(data, dict):
            return "ERROR: Expected dict with 'filename', 'old_string', and 'new_string' keys"

        filename = data.get("filename", "")
        old_string = data.get("old_string", "")
        new_string = data.get("new_string", "")

        if not filename:
            return "ERROR: No filename provided"
        if not old_string:
            return "ERROR: No old_string provided"

        filepath = safe_path(filename)

        if not os.path.exists(filepath):
            return "ERROR: File does not exist"

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        if old_string not in content:
            return "ERROR: old_string not found in file"

        new_content = content.replace(old_string, new_string, 1)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)

        return f"SUCCESS: File edited at {filepath}"

    except Exception as e:
        return f"ERROR: {str(e)}"


def run_python(data):
    """Run Python code or a Python file."""
    try:
        if isinstance(data, dict):
            code = data.get("code", "")
            filename = data.get("filename", "")
        else:
            code = str(data) if not isinstance(data, str) else data
            filename = ""

        # If it's a file path, run the file
        if (code.endswith(".py") or filename.endswith(".py")):
            filepath = safe_path(code if code.endswith(".py") else filename)
            result = subprocess.run(
                ["python3", filepath],
                capture_output=True,
                text=True,
                timeout=30
            )
        else:
            # Run as inline code
            if not code.strip():
                return "ERROR: No code provided"

            result = subprocess.run(
                ["python3", "-c", code],
                capture_output=True,
                text=True,
                timeout=30
            )

        output = result.stdout
        error = result.stderr

        if result.returncode != 0:
            return f"ERROR:\n{error}" if error else "ERROR: Execution failed with no output"

        return output if output else "SUCCESS: No output"

    except subprocess.TimeoutExpired:
        return "ERROR: Execution timed out (30s limit)"
    except Exception as e:
        return f"ERROR: {str(e)}"


def run_javascript(data):
    """Run JavaScript code using Node.js."""
    try:
        if isinstance(data, dict):
            code = data.get("code", "")
            filename = data.get("filename", "")
        else:
            code = str(data) if not isinstance(data, str) else data
            filename = ""

        # If it's a file path, run the file
        if (code.endswith(".js") or filename.endswith(".js")):
            filepath = safe_path(code if code.endswith(".js") else filename)
            result = subprocess.run(
                ["node", filepath],
                capture_output=True,
                text=True,
                timeout=30
            )
        else:
            # Run as inline code
            if not code.strip():
                return "ERROR: No code provided"

            result = subprocess.run(
                ["node", "-e", code],
                capture_output=True,
                text=True,
                timeout=30
            )

        output = result.stdout
        error = result.stderr

        if result.returncode != 0:
            return f"ERROR:\n{error}" if error else "ERROR: Execution failed with no output"

        return output if output else "SUCCESS: No output"

    except subprocess.TimeoutExpired:
        return "ERROR: Execution timed out (30s limit)"
    except FileNotFoundError:
        return "ERROR: Node.js not installed. Install with: sudo apt install nodejs"
    except Exception as e:
        return f"ERROR: {str(e)}"


# Tool registry
TOOLS = {
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "edit_file": edit_file,
    "run_python": run_python,
}


def execute_tool(tool_name, tool_input):
    """Execute a tool by name with the given input."""
    if tool_name not in TOOLS:
        available = ", ".join(TOOLS.keys())
        return f"ERROR: Unknown tool '{tool_name}'. Available tools: {available}"

    return TOOLS[tool_name](tool_input)
