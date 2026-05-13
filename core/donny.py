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

from core.playwright import PlaywrightBrowser # Core playwright class
from core.envstate import EnvState # EnvState basemodel class

# Gemini Imports
from google import genai
from google.genai import types
from google.genai.types import (
    Part,
    GenerateContentConfig,
    Content,
    Candidate,
    FunctionResponse,
    FinishReason,
)

from dotenv import load_dotenv # For reading from .env

import os 

from tools.available_tools import available_tools, file_function_map,call__file_function # For file functions

from typing import Union, Optional, Literal, Any # for extra types

import time # for sleep

from tools.constants import MAX_RECENT_TURN_WITH_SCREENSHOTS, PREDEFINED_COMPUTER_USE_FUNCTIONS

from tools.prompt_operator import prompt_operator, prompt_operator_tool

# Built-in Computer Use tools will return "EnvState".
# Custom tools return types.FunctionResponse directly
FunctionResponseT = Union[EnvState, types.FunctionResponse]

class Donny:
    
    def __init__(
      self,
      playwright: PlaywrightBrowser,
      query: str,
      model: str,
      verbose: bool = False,
    ):
        # API key and master prompt are stored in .env
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        master_prompt = os.getenv("MASTER_PROMPT")
        
        # Initialize attributes
        self._client = genai.Client(api_key=api_key)
        self._playwright = playwright
        self._query = query
        self._model = model
        self._verbose = verbose
        self.final_reasoning = None
        self._generate_content_config = genai.types.GenerateContentConfig(
            tools = [
                # 1. Computer use tool with browser environment
                types.Tool(
                    computer_use = types.ComputerUse(
                        environment = types.Environment.ENVIRONMENT_BROWSER,
                    )
                ),
                # 2. System file tools
                available_tools,
                # 3. MFA Prompt tool
                prompt_operator_tool,
            ],
            system_instruction = master_prompt,
        )

        self._contents: list[Content] = [
            Content(
                role="user",
                parts=[
                    Part(text=self._query),
                ],
            )
        ]
    
    # Method for denormalizing X
    def denormalize_x(self, x: int) -> int:
        return int(x / 1000 * self._playwright.screen_size()[0])
    
    # Method for denormalizing y
    def denormalize_y(self, y: int) -> int:
        return int(y / 1000 * self._playwright.screen_size()[1])

    # Method for handling safety confirmations
    def _get_safety_confirmation(
        self, safety: dict[str, Any]
    ) -> Literal["CONTINUE", "TERMINATE"]:
        if safety["decision"] != "require_confirmation":
            raise ValueError(f"Unknown safety decision: safety['decision']")
        print("Safety service requires explicit confirmation!")
        print(safety["explanation"])
        #decision = ""
        #while decision.lower() not in ("y", "n", "ye", "yes", "no"):
        #    decision = input("Do you wish to proceed? [Yes]/[No]\n")
        #if decision.lower() in ("n", "no"):
        #    return "TERMINATE"
        return "CONTINUE"
    
    # Method for looping
    def agent_loop(self):
        status = "CONTINUE"
        while status == "CONTINUE":
            status = self.run_one_iteration()
    
    # Method for handling functions
    def handle_action(self, action: types.FunctionCall):
      
      # handles playwright actions and returns env state
      if action.name == "open_web_browser":
          return self._playwright.open_web_browser()
      
      elif action.name == "click_at":
          x = self.denormalize_x(action.args["x"])
          y = self.denormalize_y(action.args["y"])
          return self._playwright.click_at(
              x=x,
              y=y,
          )
      
      elif action.name == "hover_at":
          x = self.denormalize_x(action.args["x"])
          y = self.denormalize_y(action.args["y"])
          return self._playwright.hover_at(
              x=x,
              y=y,
          )
      
      elif action.name == "type_text_at":
          x = self.denormalize_x(action.args["x"])
          y = self.denormalize_y(action.args["y"])
          press_enter = action.args.get("press_enter", False)
          clear_before_typing = action.args.get("clear_before_typing", True)
          return self._playwright.type_text_at(
              x=x,
              y=y,
              text=action.args["text"],
              press_enter=press_enter,
              clear_before_typing=clear_before_typing,
          )
      
      elif action.name == "scroll_document":
          return self._playwright.scroll_document(action.args["direction"])
      
      elif action.name == "scroll_at":
          x = self.denormalize_x(action.args["x"])
          y = self.denormalize_y(action.args["y"])
          magnitude = action.args.get("magnitude", 800)
          direction = action.args["direction"]

          if direction in ("up", "down"):
              magnitude = self.denormalize_y(magnitude)
          elif direction in ("left", "right"):
              magnitude = self.denormalize_x(magnitude)
          else:
              raise ValueError("Unknown direction: ", direction)
          return self._playwright.scroll_at(
              x=x, y=y, direction=direction, magnitude=magnitude
          )
      
      elif action.name == "wait_5_seconds":
          return self._playwright.wait_5_seconds()
      
      elif action.name == "go_back":
          return self._playwright.go_back()
      
      elif action.name == "go_forward":
          return self._playwright.go_forward()
      
      elif action.name == "search":
          return self._playwright.search()
      
      elif action.name == "navigate":
          return self._playwright.navigate(action.args["url"])
      
      elif action.name == "key_combination":
          return self._playwright.key_combination(
              action.args["keys"].split("+")
          )
      
      elif action.name == "drag_and_drop":
          x = self.denormalize_x(action.args["x"])
          y = self.denormalize_y(action.args["y"])
          destination_x = self.denormalize_x(action.args["destination_x"])
          destination_y = self.denormalize_y(action.args["destination_y"])
          return self._playwright.drag_and_drop(
              x=x,
              y=y,
              destination_x=destination_x,
              destination_y=destination_y,
          )
      
      # Handle the custom functions here. Custom functions return FunctionResponse directly
      elif action.name in file_function_map:
          return call__file_function(action, self._verbose)
      
      elif action.name == "prompt_operator":
          return prompt_operator()
      
      else:
          raise ValueError(f"Unsupported function: {action}")

    # Method for getting model response
    def get_model_respons(
            self, max_retries = 20, base_delay_s = 1
        ) -> types.GenerateContentResponse:

        for attempt in range(max_retries):
            try:
                response = self._client.models.generate_content(
                    model=self._model,
                    contents=self._contents,
                    config=self._generate_content_config,
                )
                return response
            except Exception as e:
                print(f"\n Error raised in get_model_response:\n*****************\n{e}\n*****************\n")
                if attempt < max_retries - 1:
                    delay = base_delay_s * (2*attempt)
                    message = (
                        f"Generating content failed on attempt {attempt + 1}. "
                        f"Retrying in {delay} seconds...\n"
                    )
                    print(f"\n{message}\n")
                    time.sleep(delay)
                else:
                    print(f"Generating content failed after {max_retries} attempts.\n",)
                    raise
    
    # Method for extracting text from model response candidate
    def get_text(self, candidate: Candidate) -> Optional[str]:

        if not candidate.content or not candidate.content.parts:
            return None
        
        text = []
        
        for part in candidate.content.parts:
            if part.text:
                text.append(part.text)
        
        return " ".join(text) or None
    
    # Method for extracting function calls from model response candidate
    def extract_function_calls(self, candidate: Candidate) -> list[types.FunctionCall]:

        if not candidate.content or not candidate.content.parts:
            return None
        
        ret = []

        for part in candidate.content.parts:
            if part.function_call:
                ret.append(part.function_call)
        
        return ret
    
    # Method for executing one iteration of the agent loop
    def run_one_iteration(self) -> Literal["COMPLETE", "CONTINUE"]:

        # Gen response from model
        
        # Verbose handling
        if self._verbose:
            print("\nGenerating Response from model...\n")

            try:
                response = self.get_model_respons()
            except Exception as e:
                return "COMPLETE"
        
        # Normal handling
        else:
            try:
                response = self.get_model_respons()
            except Exception as e:
                return "COMPLETE"
            
        if not response.candidates:
            if response.prompt_feedback and response.prompt_feedback.block_reason:
                raise ValueError(f"Response was blocked due to safety. Feedback: {response.prompt_feedback}")
            print("Response has no candidates!")
            print(response)
            raise ValueError("Empty response")
        
        # Get text and function calls from response
        candidate = response.candidates[0]

        # Add model turn to conversation history
        if candidate.content:
            self._contents.append(candidate.content)
        
        reasoning = self.get_text(candidate)
        function_calls = self.extract_function_calls(candidate)

        # Retry the request in case of malformed FCs.
        if (
            not function_calls
            and not reasoning
            and candidate.finish_reason == FinishReason.MALFORMED_FUNCTION_CALL
        ):
            return "CONTINUE"

        if not function_calls:
            print(f"Agent Loop Complete: {reasoning}")
            self.final_reasoning = reasoning
            return "COMPLETE"
        
        if self._verbose:
            print("\nFunction Calls: \n********************\n\n")     
                
        for function_call in function_calls:
            # Print the function call and any reasoning.
            function_call_str = f"Name: {function_call.name}"
            if function_call.args:
                function_call_str += f"\nArgs:"
                for key, value in function_call.args.items():
                    function_call_str += f"\n  {key}: {value}"

            if self._verbose:
                print(f"{function_call_str}")

        if self._verbose:
            print("\n\n********************\n")

        function_responses = []

        for function_call in function_calls:
            
            extra_fr_fields = {}

            if function_call.args and (
                safety := function_call.args.get("safety_decision")
            ):
                decision = self._get_safety_confirmation(safety)
                if decision == "TERMINATE":
                    print("Terminating agent loop")
                    return "COMPLETE"
                # Explicitly mark the safety check as acknowledged.
                extra_fr_fields["safety_acknowledgement"] = "true"

            if self._verbose:
                print(f"\nSending command to Playwright to execute {function_call.name}\n")
                fc_result = self.handle_action(function_call)
            
            else:
                fc_result = self.handle_action(function_call)

            if isinstance(fc_result, EnvState):
                function_responses.append(
                    FunctionResponse(
                        name=function_call.name,
                        response={
                            "url": fc_result.url,
                            **extra_fr_fields,
                        },
                        parts=[
                            types.FunctionResponsePart(
                                inline_data=types.FunctionResponseBlob(
                                    mime_type="image/png", data=fc_result.screenshot
                                )
                            )
                        ],
                    )
                )
            
            elif isinstance(fc_result, types.FunctionResponse):
                function_responses.append(fc_result)

        self._contents.append(
            Content(
                role="user",
                parts=[Part(function_response=fr) for fr in function_responses],
            )
        )

        # only keep screenshots in the few most recent turns, remove the screenshot images from the old turns.
        turn_with_screenshots_found = 0
        for content in reversed(self._contents):
            if content.role == "user" and content.parts:
                # check if content has screenshot of the predefined computer use functions.
                has_screenshot = False
                for part in content.parts:
                    if (
                        part.function_response
                        and part.function_response.parts
                        and part.function_response.name
                        in PREDEFINED_COMPUTER_USE_FUNCTIONS
                    ):
                        has_screenshot = True
                        break

                if has_screenshot:
                    turn_with_screenshots_found += 1
                    # remove the screenshot image if the number of screenshots exceed the limit.
                    if turn_with_screenshots_found > MAX_RECENT_TURN_WITH_SCREENSHOTS:
                        for part in content.parts:
                            if (
                                part.function_response
                                and part.function_response.parts
                                and part.function_response.name
                                in PREDEFINED_COMPUTER_USE_FUNCTIONS
                            ):
                                part.function_response.parts = None

        return "CONTINUE"
    