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
from tools.constants import MAX_READ_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    
    try:
        
        absolute_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(absolute_path, file_path))

        is_valid_target_file = os.path.commonpath([absolute_path, target_file]) == absolute_path

        if is_valid_target_file != True:
        
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if os.path.isfile(target_file) != True:
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file, 'r') as file:
            contents = file.read(MAX_READ_CHARS)
            # After reading the first MAX_CHARS...
            if file.read(1):
                contents += f'[...File "{file_path}" truncated at {MAX_READ_CHARS} characters]'
            return contents
    
    except Exception as e:
        return f"Error: {e}"
    
schema_get_file_contents = types.FunctionDeclaration(
    name="get_file_content",
    description="Returns the contents of a file as text specified by file path relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Filepath of file to read contents from, relative to the working directory",
            ),
        },
    ),
)