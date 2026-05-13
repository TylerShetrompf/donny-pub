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
import argparse
from core.donny import Donny
from core.playwright import PlaywrightBrowser

def main() -> int:
    
    parser = argparse.ArgumentParser(description="Run the browser agent with a query.")
    
    parser.add_argument(
        "--query",
        type=str,
        required=True,
        help="The query for the browser agent to execute.",
    )
    
    parser.add_argument(
        "--initial_url",
        type=str,
        default="https://www.duckduckgo.com",
        help="The inital URL loaded for the computer.",
    )
    
    parser.add_argument(
        "--highlight",
        action="store_true",
        default=False,
        help="If possible, highlight the location of the mouse.",
    )
    
    parser.add_argument(
        "--model",
        default='gemini-3-flash-preview',
        help="Set which main model to use.",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Enable or disable verbose output.",
    )
    
    args = parser.parse_args()

    # Initialize playwright browser
    playwright = PlaywrightBrowser(
        initial_url = args.initial_url,
        highlight_mouse = args.highlight,
    )

    with playwright as playwright_browser:
        donny = Donny(
            playwright = playwright_browser,
            query = args.query,
            model = args.model,
            verbose = args.verbose,
        )
        donny.agent_loop()
    return 0



if __name__ == "__main__":
    main()