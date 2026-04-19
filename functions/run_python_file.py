import os
import subprocess

from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    abs_working_dir = os.path.abspath(working_directory)
    abs_path = os.path.abspath(os.path.join(abs_working_dir, file_path))
    check_path_inside_wdir = (
        os.path.commonpath([abs_path, abs_working_dir]) == abs_working_dir
    )

    # List of Checks
    if not check_path_inside_wdir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(abs_path):
        return f'Error: File "{file_path}" does not exist or is not a file'

    if not abs_path.endswith(".py"):
        return f'Error: File "{file_path}" is not a Python file'

    # Creating a Subprocess
    command_list = ["python", abs_path]
    if args:
        command_list.extend(args)
    try:
        output_str = ""
        result = subprocess.run(
            command_list,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=abs_working_dir,
        )
        if result.returncode != 0:
            output_str += f"Process exited with code {result.returncode} \n"
        if not result.stderr and not result.stdout:
            output_str += "No output produced"
        else:
            output_str += f"STDOUT: {result.stdout} \nSTDERR: {result.stderr}"
        return output_str
    except Exception as e:
        return f'Error: executing Python file "{file_path}" failed: {e}'


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file at the specified path relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of arguments to pass to the Python file",
                items=types.Schema(
                    type=types.Type.STRING,
                ),
            ),
        },
    ),
)
