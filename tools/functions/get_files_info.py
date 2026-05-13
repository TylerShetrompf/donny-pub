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

def get_files_info(working_directory, directory="."):
    
    try:

        absolute_path = os.path.abspath(working_directory)
        target_directory = os.path.normpath(os.path.join(absolute_path, directory))

        is_valid_target_dir = os.path.commonpath([absolute_path, target_directory]) == absolute_path

        # Make sure path is valid directory
        if os.path.isdir(target_directory) != True:
            return f'Error: "{target_directory}" is not a directory'
        
        # Make sure path is in permitted directory
        if is_valid_target_dir != True:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        # Get list of items in dir
        items_in_dir = os.listdir(target_directory)

        string = ""

        # Put together and return output string
        for item in items_in_dir:
            item_path = os.path.join(target_directory, item)
            if os.path.isdir(item_path) == True:
                string += f"- {item}: file_size={os.path.getsize(item_path)}, is_dir=True"
            else:
                string += f"- {item}: file_size={os.path.getsize(item_path)}, is_dir=False"
            string += "\n"
        return string
    
    # Handle exceptions
    except Exception as e:
        return f"Error: {e}"
    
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