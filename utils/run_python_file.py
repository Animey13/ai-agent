import subprocess


def run_python_file(filename):
    """
    Runs a Python file and returns its output.
    """

    try:
        result = subprocess.run(
            ["python", filename],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return result.stdout
        else:
            return result.stderr

    except Exception as e:
        return str(e)
