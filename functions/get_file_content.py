import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the contents of a file in a specified directory relative to the working directory, reading up to 10,000 chars then truncating.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path",
            ),
        },
        required=["file_path"]
    ),
)

def get_file_content(working_directory, file_path):
        try:
            working_dir_abs = os.path.abspath(working_directory)
            target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
            valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
            if not valid_target_dir:
                return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
            if not os.path.isfile(target_dir):
                return f'Error: File not found or is not a regular file: "{file_path}"'
            
            with open(target_dir, "r") as f:
                file_content_string = f.read(10000)
                if f.read(1):
                    file_content_string += f'[...File "{file_path}" truncated at {10000} characters]'
                return file_content_string
        
        except Exception as e:
             return f"Error: {e}"
        