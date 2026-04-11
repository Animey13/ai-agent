from core.agent import run_agent

print("=" * 60)
print("AI CODING AGENT")
print("=" * 60)
print("\nCommands: 'exit' or 'quit' to stop")
print("Capabilities: read, write, edit files | run Python code")
print("=" * 60)

while True:
    try:
        user_input = input("\nYou: ")

        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        if not user_input.strip():
            continue

        result = run_agent(user_input)

    except KeyboardInterrupt:
        print("\n\nInterrupted. Goodbye!")
        break
    except Exception as e:
        print(f"\nERROR: {str(e)}")
