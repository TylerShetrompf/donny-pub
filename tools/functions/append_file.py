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

import os
from google.genai import types

def append_file(working_directory, file_path, content):

    try:
            
        absolute_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(absolute_path, file_path))

        is_valid_target_file = os.path.commonpath([absolute_path, target_file]) == absolute_path

        if is_valid_target_file != True:
        
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if os.path.isdir(target_file) == True:
        
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        
        os.makedirs(os.path.dirname(target_file), exist_ok=True)

        with open(target_file, "a") as file:
            file.write(content)
            file.close()
        
        return f'Successfully appended to "{file_path}" ({len(content)} characters written)'

    except Exception as e:

        return f"Error: {e}"
    
schema_append_file = types.FunctionDeclaration(
    name="append_file",
    description="Append a row to a CSV file at a specified file path relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of file to be appended to, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to be appended onto the specified file",
            ),
        },
    ),
)