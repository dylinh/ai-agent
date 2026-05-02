import os
import argparse
from prompts import system_prompt 
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import available_functions, call_function
def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise Exception("API key has not been found")

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    client = genai.Client(api_key=api_key)
    for _ in range(20):
        response = client.models.generate_content(model="gemini-2.5-flash", contents=messages, config=types.GenerateContentConfig(system_instruction=system_prompt, tools=[available_functions]))

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)
        

        if response.usage_metadata is None:
            raise RuntimeError("Failed to access usage metadata")
        
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        if response.function_calls:
            function_results = []
            for res in response.function_calls:
                function_call_result = call_function(res)
                if len(function_call_result.parts) == 0:
                    raise Exception("Empty parts list")
                if function_call_result.parts[0].function_response == None:
                    raise Exception("Not a function response object")
                if function_call_result.parts[0].function_response.response == None:
                    raise Exception("No function result")
                
                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        
            messages.append(types.Content(role="user", parts=function_results))
        else:
            print(f"{response.text}")
            return
        
    sys.exit(1)

if __name__ == "__main__":
    main()
