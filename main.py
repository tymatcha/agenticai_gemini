import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import available_functions, call_function
from prompts import system_prompt

parser = argparse.ArgumentParser(description="myaiagent")
parser.add_argument("user_prompt", type=str, help="prompt to give to the agent")
parser.add_argument("--verbose", action="store_true", help="enables verbose output")
args = parser.parse_args()
# Now we can access `args.user_prompt`
# below are user input and list of messages
user_input = args.user_prompt
messages = [types.Content(role="user", parts=[types.Part(text=user_input)])]
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("api key invalid")
client = genai.Client(api_key=api_key)


def main():
    for i in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
                temperature=0,
            ),
        )

        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        if args.verbose:
            print(f"User prompt: {user_input}")
            print(
                f"Prompt tokens: {response.usage_metadata.prompt_token_count} \nResponse tokens: {response.usage_metadata.candidates_token_count}"
            )

        if response.function_calls:
            list_of_function_results = []
            for function_call in response.function_calls:
                # work on each function call:
                function_call_result = call_function(
                    function_call=function_call, verbose=args.verbose
                )
                # checking validity of function call result obj
                if not function_call_result.parts:
                    raise Exception(
                        f"Function call {function_call.name} returned no parts"
                    )
                if not function_call_result.parts[0].function_response:
                    raise Exception(
                        f"Function call {function_call.name} returned no function response"
                    )
                if not function_call_result.parts[0].function_response.response:
                    raise Exception(
                        f"Function call {function_call.name} returned no result"
                    )

                # func call obj is valid from here onwards

                list_of_function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )
            messages.append(types.Content(role="user", parts=list_of_function_results))

        else:
            print("Final response")
            print(response.text)
            break

    else:
        print("max iterations hit without a result")
        sys.exit(1)


if __name__ == "__main__":
    main()
