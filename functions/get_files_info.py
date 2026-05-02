import os
from google.genai import types
from . import get_file_content
from . import run_python_file
from . import write_file

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

available_functions = types.Tool(
    function_declarations=[schema_get_files_info, get_file_content.schema_get_file_content, run_python_file.schema_run_python_file, write_file.schema_write_file],
)

def call_function(function_call, verbose=False):
    if verbose:
        print(f"Calling function: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")

    function_map = {
    "get_file_content": get_file_content.get_file_content,
    "get_files_info": get_files_info,
    "run_python_file": run_python_file.run_python_file,
    "write_file": write_file.write_file
    # etc.
    }

    function_name = function_call.name or ""

    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[types.Part.from_function_response(name=function_name,response={"error": f"Unknown function: {function_name}"},)
                   ],) 

    args = dict(function_call.args) if function_call.args else {}

    args["working_directory"] = "./calculator"

    function_result = function_map[function_name](**args)

    return types.Content(
    role="tool",
    parts=[
        types.Part.from_function_response(
            name=function_name,
            response={"result": function_result},
        )
    ],)


def get_files_info(working_directory, directory="."):
    try: 
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        file_contents = []

        for item in os.listdir(target_dir):
            path = os.path.normpath(f"{target_dir}/{item}")
            item_string = f'- {item}: file_size={os.path.getsize(path)} bytes, is_dir={os.path.isdir(path)}'
            file_contents.append(item_string)

        if file_contents:
            return "\n".join(file_contents)
            
    except Exception as e:
        return (f'Error: {e}')

    



     


    