import sys
from core.agent import run_agent


def main():

    # If command-line argument is passed
    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
        response = run_agent(user_input)
        print("\n✅ Result:\n", response)
        return

    # Otherwise fallback to interactive mode
    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        response = run_agent(user_input)
        print("\nAgent:", response)


if __name__ == "__main__":
    main()
