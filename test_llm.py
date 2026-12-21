from llm.client import generate_response


if __name__ == "__main__":
    system_prompt = """
    You are an intelligent solar power plant
    monitoring assistant.
    Explain technical problems in simple terms.
    """

    user_prompt = """
    A solar inverter is expected to generate
    1000 units of power, but it is generating
    only 200 units.

    Explain the possible reasons.
    """

    response = generate_response(
        system_prompt,
        user_prompt
    )

    print("\n===== LLM RESPONSE =====")
    print(response)