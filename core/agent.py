import ollama
import json

from utils.get_files_info import get_files_info
from utils.get_file_content import get_file_content
from utils.write_file import write_file
from utils.run_python_file import run_python_file


# ------------------ PLANNER ------------------

def create_plan(user_prompt):
    planning_prompt = f"""
Break this task into clear steps:

Task: {user_prompt}

Return steps as a numbered list.
"""

    response = ollama.chat(
        model="llama3.2",
        messages=[{"role": "user", "content": planning_prompt}]
    )

    return response["message"]["content"]


# ------------------ TOOL EXECUTION ------------------

def execute_tool(tool, tool_input):
    try:
        if tool == "get_files_info":
            return get_files_info(tool_input or ".")

        elif tool == "get_file_content":
            return get_file_content(tool_input)

        elif tool == "write_file":
            filename, content = tool_input.split("::", 1)
            return write_file(filename, content)

        elif tool == "run_python_file":
            output = run_python_file(tool_input)

            # Self-healing detection
            if "Traceback" in output or "Error" in output:
                return f"ERROR:\n{output}"

            return f"SUCCESS:\n{output}"

        return "Invalid tool"

    except Exception as e:
        return f"Tool execution error: {str(e)}"


# ------------------ JSON PARSER ------------------

def try_parse_json(text):
    try:
        return json.loads(text)
    except:
        return None


# ------------------ MAIN AGENT ------------------

def run_agent(user_prompt):

    # Step 1: Planning
    plan = create_plan(user_prompt)
    print("\n🧠 Plan:\n", plan, "\n")

    system_prompt = """
You are an autonomous AI coding agent.

Rules:
- Think step by step
- Use tools when necessary
- ALWAYS return valid JSON when calling tools
- If tool fails, fix the issue and retry
- When task is complete, return final answer

Available tools:
1. get_files_info(directory)
2. get_file_content(filename)
3. write_file(filename::content)
4. run_python_file(filename)

Tool format:
{
  "tool": "tool_name",
  "input": "input_here"
}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Task: {user_prompt}\n\nPlan:\n{plan}"}
    ]

    # Step loop
    for step in range(10):

        response = ollama.chat(
            model="llama3.2",
            messages=messages
        )

        output = response["message"]["content"]
        print(f"\n[Step {step+1}] {output}\n")

        messages.append({"role": "assistant", "content": output})

        data = try_parse_json(output)

        if data:
            tool = data.get("tool")
            tool_input = data.get("input")

            result = execute_tool(tool, tool_input)

            # Self-healing logic
            if "ERROR:" in result:
                messages.append({
                    "role": "user",
                    "content": f"The code failed with this error:\n{result}\nFix it."
                })
            else:
                messages.append({
                    "role": "user",
                    "content": f"Tool result: {result}"
                })

        else:
            # Final answer
            return output

    return "Stopped after max steps"
