from google.genai import types

from .get_file_content import get_file_content, schema_get_file_content
from .get_files_info import get_files_info, schema_get_files_info
from .run_python_file import run_python_file, schema_run_python_file
from .write_file import schema_write_file, write_file

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_write_file,
        schema_run_python_file,
        schema_get_file_content,
    ]
)


def call_function(function_call, verbose=False):
    # function_call is types.FunctionCall
    if verbose:
        print(f"im calling function w args: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling the function: {function_call.name}")

    function_map = {
        "get_files_info": get_files_info,
        "write_file": write_file,
        "run_python_file": run_python_file,
        "get_file_content": get_file_content,
    }

    function_name = function_call.name or ""
    if function_name in function_map:
        args_copy = dict(function_call.args) if function_call.args else {}
        args_copy["working_directory"] = "./calculator"
        function_result = function_map[function_name](**args_copy)
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": function_result},
                )
            ],
        )

    else:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
