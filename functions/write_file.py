import os

from google.genai import types


def write_file(working_directory, file_path, content):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_path = os.path.abspath(os.path.join(abs_working_dir, file_path))
        check_path_inside_wdir = (
            os.path.commonpath([abs_path, abs_working_dir]) == abs_working_dir
        )

        if not check_path_inside_wdir:
            return (
                f"Error: Cannot read {file_path} as it is outside the working directory"
            )

        if os.path.isdir(abs_path):
            return f"Error: Cannot write to {file_path} as it is a directory"

        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, "w") as f:
            f.write(content)
        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )

    except Exception as e:
        return f"Error writing to {file_path}: {str(e)}"


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a file at the specified path relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write to the file",
            ),
        },
    ),
)
