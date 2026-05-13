# Copyright 2026 Shetrompf Consulting, LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.genai import types # for handling Gemini API request and response objects

from tools.functions.get_files_info import get_files_info, schema_get_files_info
from tools.functions.get_file_content import get_file_content, schema_get_file_contents
from tools.functions.run_python_file import run_python_file, schema_run_python_file
from tools.functions.write_file import write_file, schema_write_file
from tools.functions.append_file import append_file, schema_append_file

from tools.constants import WORKING_DIR

# create tool object with functions available to agent
available_tools = types.Tool(
    function_declarations=[schema_get_files_info,schema_get_file_contents,schema_write_file,schema_append_file]
)

# map function names to actual functions in dictionary
file_function_map = {
    "get_file_content": get_file_content,
    "get_files_info": get_files_info,
    "run_python_file": run_python_file,
    "write_file": write_file,
    "append_file": append_file
}


# function to call functions
def call__file_function(function_call, verbose=False):
    
    # handle verbose arg
    if verbose != False:
        
        print(f"Calling function: {function_call.name}({function_call.args})")

    else:
        print(f" - Calling function: {function_call.name}")

    # make sure function name exists else it is blank
    func_name = function_call.name or ""

    # return error if function name does not exist
    if func_name not in file_function_map:
        
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=func_name,
                    response={"error": f"Unknown function: {func_name}"},
                )
            ],
        )
    
    else:
        # add arguments to copy dictionary if they exist, otherwise blank dict
        args = dict(function_call.args) if function_call.args else {}
        
        # Process safety flag if present
        extra_fr_fields = {}
        if "safety_decision" in args:
            extra_fr_fields["safety_acknowledgement"] = "true"
            throwaway = args.pop("safety_decision")

        # manually set working directory for testing
        args["working_directory"] = WORKING_DIR

        # execute function and store result
        function_result = file_function_map[func_name](**args)

    # Return results as Content object
    return types.FunctionResponse(
        name=func_name,
        response={
            "result": function_result,
            **extra_fr_fields,    
        },
    )