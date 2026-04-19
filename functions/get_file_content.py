import os

from google.genai import types

from config import MAX_CHARS


def get_file_content(working_directory, file_path):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_path = os.path.abspath(os.path.join(abs_working_dir, file_path))
        check_path_inside_wdir = (
            os.path.commonpath([abs_path, abs_working_dir]) == abs_working_dir
        )

        if not check_path_inside_wdir:
            return f"Cannot read {file_path} as it is outside the working directory"

        if os.path.isfile(abs_path):
            with open(abs_path, "r") as f:
                file_data = f.read(MAX_CHARS)
                if f.read(1):
                    file_data += (
                        f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                    )
            return file_data
        else:
            return f"Cannot read {file_path} as it is not a file"
    except Exception as e:
        return f"Error reading {file_path}: {str(e)}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the content of a file at the specified path relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
    ),
)
