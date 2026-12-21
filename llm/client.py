from functools import lru_cache

from google import genai
from google.genai import types

from config import MODEL, gemini_key


@lru_cache(maxsize=1)
def get_client():
    return genai.Client(
        api_key=gemini_key(), http_options=types.HttpOptions(timeout=30000)
    )


# 5. Standard LLM generation
def generate_response(system_prompt: str, user_prompt: str) -> str:

    response = get_client().models.generate_content(
        model=MODEL,
        contents=user_prompt,
        config=types.GenerateContentConfig(system_instruction=system_prompt),
    )

    return response.text


# 6. LLM generation with automatic function calling
def generate_with_tools(system_prompt: str, user_prompt: str, tools: list) -> str:

    response = get_client().models.generate_content(
        model=MODEL,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt, tools=tools
        ),
    )

    return response.text


# 7. Manual function calling
def generate_with_manual_tools(
    system_prompt: str, user_prompt: str, tools: list
) -> str:

    # 1. Create a tool registry
    tool_registry = {tool.__name__: tool for tool in tools}

    # 2. Initialize conversation history
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    # 3. Configure Gemini
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=tools,
        automatic_function_calling=(types.AutomaticFunctionCallingConfig(disable=True)),
    )

    # 4. Start the tool calling loop
    max_rounds = 5

    for step in range(max_rounds + 1):
        response = get_client().models.generate_content(
            model=MODEL, contents=messages, config=config
        )

        # 5. Extract requested function calls
        function_calls = response.function_calls

        # 6. If no tools are requested, return answer
        if not function_calls:
            return response.text or "No text response received."

        if step == max_rounds:
            break

        # 7. Preserve the LLM response in history
        messages.append(response.candidates[0].content)

        tool_responses = []

        # 8. Execute each requested function
        for function_call in function_calls:
            function_name = function_call.name

            arguments = dict(function_call.args or {})

            # 9. Look up and execute registered tool
            if function_name not in tool_registry:
                result = {"error": "Tool is not registered."}

            else:
                selected_tool = tool_registry[function_name]

                try:
                    result = selected_tool(**arguments)

                except Exception:
                    result = {"error": "Tool execution failed. Check the inputs."}

            # 10. Construct function response
            tool_responses.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        name=function_name, id=function_call.id, response=result
                    )
                )
            )

        # 11. Append tool results to history
        messages.append(types.Content(role="user", parts=tool_responses))

    # 12. Prevent unlimited tool execution
    return "Maximum tool calling rounds reached."
