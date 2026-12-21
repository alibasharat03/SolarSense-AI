
from agents.langgraph_agent import run_agent


if __name__ == "__main__":
    while True:

        user_prompt = input("\nYou: ")

        if user_prompt.lower().strip() in ["exit", "quit"]:
            break

        response = run_agent(user_prompt)

        print("\nAgent:", response)
