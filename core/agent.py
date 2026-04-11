import ollama
import json
import re
from core.tools import execute_tool

MODEL = "llama3.2:1b"  # Faster, lighter model (1.3GB vs 776MB but more efficient)
MAX_ITERATIONS = 2  # Minimal iterations for speed


def call_llm(messages):
    """Call the LLM and return the response."""
    response = ollama.chat(
        model=MODEL,
        messages=messages,
        options={
            "num_predict": 512,  # Reduced from 1024 for faster generation
            "temperature": 0.2,  # Lower for more deterministic/faster output
        }
    )
    return response["message"]["content"]


def extract_tool_calls(text):
    """Extract tool call from LLM response.
    Expected format: TOOL: tool_name\nINPUT: {json_input}
    """
    tool_match = re.search(r'TOOL:\s*(\w+)', text)
    input_match = re.search(r'INPUT:\s*({.+?})', text, re.DOTALL)

    if tool_match:
        tool_name = tool_match.group(1)
        tool_input = {}
        if input_match:
            try:
                tool_input = json.loads(input_match.group(1).strip())
            except json.JSONDecodeError:
                input_text = input_match.group(1).strip()
                if input_text:
                    tool_input = {"input": input_text}
        return tool_name, tool_input

    return None, None


def extract_code(text):
    """Extract Python code from LLM response."""
    code_blocks = re.findall(r'```python\n(.*?)\n```', text, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()

    code_blocks = re.findall(r'```\n(.*?)\n```', text, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()

    return None


def run_agent(user_input, verbose=True, status_callback=None):
    """Run the agent loop with tool-use capability.

    Args:
        user_input: The task to execute
        verbose: If True, print to console (CLI mode)
        status_callback: Optional callback for status updates (UI mode)

    Returns:
        tuple: (formatted_response, code_generated, execution_output)
    """

    system_prompt = """CODE-ONLY assistant. Generate ONLY Python code, no explanations.

For ANY task, write Python code that accomplishes it.

Examples:
- "print hello" -> print("hello")
- "calculate 5+5" -> print(5+5)
- "list files" -> import os; print(os.listdir("."))

Output format: Just the code, nothing else.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ]

    if verbose:
        print("\n" + "=" * 60)
        print("AGENT RUNNING")
        print("=" * 60)

    iteration = 0
    tool_outputs = []
    generated_code = None
    execution_output = None

    while iteration < MAX_ITERATIONS:
        iteration += 1

        if verbose:
            print(f"\n[Iteration {iteration}]")
        if status_callback:
            status_callback(f"Thinking (iteration {iteration})...")

        # Get LLM response
        response = call_llm(messages)

        if verbose:
            print(f"\nLLM: {response[:200]}..." if len(response) > 200 else f"\nLLM: {response}")

        # Check for final answer
        if "ANSWER:" in response:
            answer = response.split("ANSWER:")[1].strip()
            if verbose:
                print("\n" + "=" * 60)
                print("FINAL ANSWER")
                print("=" * 60)
                print(answer)
            if tool_outputs and verbose:
                print("\n[Tool outputs:]")
                for out in tool_outputs:
                    print(f"  - {out['tool']}: {out['result'][:100]}...")
            return answer, generated_code, execution_output

        # Check for tool call
        tool_name, tool_input = extract_tool_calls(response)
        if tool_name:
            if verbose:
                print(f"\n[Calling tool: {tool_name}]")
            if status_callback:
                status_callback(f"Using tool: {tool_name}...")

            result = execute_tool(tool_name, tool_input)

            if verbose:
                print(f"[Result]: {result[:200]}..." if len(result) > 200 else f"[Result]: {result}")

            messages.append({"role": "assistant", "content": response})
            messages.append({"role": "user", "content": f"Tool result: {result}"})
            tool_outputs.append({"tool": tool_name, "result": result})
            continue

        # Check for code to run directly
        code = extract_code(response)
        if code:
            generated_code = code
            if verbose:
                print(f"\n[Found code, executing...]")
                print(f"Code:\n{code}")
            if status_callback:
                status_callback("Executing code...")

            # Write the code
            write_result = execute_tool("write_file", {"filename": "generated.py", "content": code})
            if verbose:
                print(f"[Write result]: {write_result}")

            # Run the code
            run_result = execute_tool("run_python", {"filename": "generated.py"})
            execution_output = run_result
            if verbose:
                print(f"[Run result]: {run_result}")

            messages.append({"role": "assistant", "content": response})
            messages.append({"role": "user", "content": f"Code execution result: {run_result}"})
            tool_outputs.append({"tool": "run_python", "result": run_result})

            # Return the code and output
            formatted = f"## Generated Code\n\n```python\n{code}\n```\n\n## Output\n\n```\n{run_result}\n```"

            if verbose:
                print("\n" + "=" * 60)
                print("GENERATED CODE & OUTPUT")
                print("=" * 60)
                print(f"\n[Code]:\n{code}\n")
                print(f"[Output]:\n{run_result}")

            return formatted, generated_code, execution_output

        # No tool call or code found
        messages.append({"role": "assistant", "content": response})
        messages.append({"role": "user", "content": "Please use a tool call (TOOL: name\\nINPUT: {...}) or provide code."})

    if verbose:
        print("\n[Max iterations reached]")
    return "ERROR: Max iterations reached without completing the task", None, None
