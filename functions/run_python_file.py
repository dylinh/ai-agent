import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Allows you to execute python files with potential arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path",
            ), 
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="The array of arguments",
                items=types.Schema(type=types.Type.STRING, description="the specific arguments" )
            )
        },
        required=["file_path"]
    ),
)

def run_python_file(working_directory, file_path, args=None):
        try: 
            working_dir_abs = os.path.abspath(working_directory)
            target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
            valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
            if not valid_target_dir:
                return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
            if not os.path.isfile(target_dir):
                return f'Error: "{file_path}" does not exist or is not a regular file'
            if not target_dir.endswith(".py"):
                return f'Error: "{file_path}" is not a Python file'
            
            command = ["python", os.path.abspath(target_dir)]

            if args:
                 command.extend(args)

            processObj = subprocess.run(command, text=True, timeout=30, capture_output=True)

            string = ""

            if processObj.returncode != 0:
                string += f"Process exited with code {processObj.returncode}\n"
            if processObj.stdout == "" and processObj.stderr == "":
                string+= f"No output produced\n"
            else:
                if processObj.stdout:
                    string += f"STDOUT: {processObj.stdout}\n"
                if processObj.stderr:
                     string+= f"STDERR: {processObj.stderr}\n"
                     
            return string
        except Exception as e:
             return f"Error: executing Python file: {e}"

