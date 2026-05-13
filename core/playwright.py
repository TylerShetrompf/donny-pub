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

import playwright.sync_api
from playwright.sync_api import sync_playwright
from tools.constants import SCREEN_HEIGHT, SCREEN_WIDTH
import time
from core.envstate import EnvState
from typing import Literal

user_data = "./browser-data"

PLAYWRIGHT_KEY_MAP = {
    "backspace": "Backspace",
    "tab": "Tab",
    "return": "Enter",  # Playwright uses 'Enter'
    "enter": "Enter",
    "shift": "Shift",
    "control": "ControlOrMeta",
    "alt": "Alt",
    "escape": "Escape",
    "space": "Space",  # Can also just be " "
    "pageup": "PageUp",
    "pagedown": "PageDown",
    "end": "End",
    "home": "Home",
    "left": "ArrowLeft",
    "up": "ArrowUp",
    "right": "ArrowRight",
    "down": "ArrowDown",
    "insert": "Insert",
    "delete": "Delete",
    "semicolon": ";",  # For actual character ';'
    "equals": "=",  # For actual character '='
    "multiply": "Multiply",  # NumpadMultiply
    "add": "Add",  # NumpadAdd
    "separator": "Separator",  # Numpad specific
    "subtract": "Subtract",  # NumpadSubtract, or just '-' for character
    "decimal": "Decimal",  # NumpadDecimal, or just '.' for character
    "divide": "Divide",  # NumpadDivide, or just '/' for character
    "f1": "F1",
    "f2": "F2",
    "f3": "F3",
    "f4": "F4",
    "f5": "F5",
    "f6": "F6",
    "f7": "F7",
    "f8": "F8",
    "f9": "F9",
    "f10": "F10",
    "f11": "F11",
    "f12": "F12",
    "command": "Meta",  # 'Meta' is Command on macOS, Windows key on Windows
}

class PlaywrightBrowser:
    
    def __init__(
        self, 
        screen_size: tuple[int, int] = [SCREEN_WIDTH, SCREEN_HEIGHT],
        initial_url: str = "https://duckduckgo.com",
        search_url: str = "https://duckduckgo.com",
        highlight_mouse: bool = False,
    ):
        
        self._screen_size = screen_size
        self._initial_url = initial_url
        self._search_url = search_url
        self._highlight_mouse = highlight_mouse
    
    # function to overwrite current page with popups, as model only supports a single tab
    def _handle_new_page(self, new_page: playwright.sync_api.Page):
        new_url = new_page.url
        new_page.close()
        self._page.goto(new_url)
        print(f"\n New page handler fired with URL: {new_url} \n")

    # Entry function
    def __enter__(self):
        # Start Playwright browser
        self._playwright = sync_playwright().start()

        # Headless false to see actions
        self._browser = self._playwright.chromium.launch_persistent_context(
            user_data_dir=user_data,
            headless=False,
            viewport={"width": self._screen_size[0], "height": self._screen_size[1]},
        )

        # Create context and page
        #self._context = self._browser.new_context(
        #    viewport={"width": self._screen_size[0], "height": self._screen_size[1]}
        #)

        self._page = self._browser.new_page()
        #self._page = self._context.new_page()
        self._page.goto(self._initial_url)

        #self._context.on("page", self._handle_new_page)
        self._browser.on("page", self._handle_new_page)

        print("\n Opened initial playwright window. \n")

        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        #if self._context:
        #    self._context.close()
        try:
            self._browser.close()
        except Exception as e:
            # Browser was already shut down because of SIGINT or such.
            if "Browser.close: Connection closed while reading from the driver" in str(
                e
            ):
                pass
            else:
                raise

        self._playwright.stop()

    def open_web_browser(self):
        return self.current_state()
    
    # Gets current state of browser
    def current_state(self):
        #self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        time.sleep(3)
        screenshot_bytes = self._page.screenshot(type="png", full_page=False)
        return EnvState(screenshot = screenshot_bytes, url = self._page.url)

    def highlight_mouse(self, x:int, y:int):
        if not self._highlight_mouse:
            return
        
        self._page.evaluate(
            f"""
        () => {{
            const element_id = "playwright-feedback-circle";
            const div = document.createElement('div');
            div.id = element_id;
            div.style.pointerEvents = 'none';
            div.style.border = '4px solid red';
            div.style.borderRadius = '50%';
            div.style.width = '20px';
            div.style.height = '20px';
            div.style.position = 'fixed';
            div.style.zIndex = '9999';
            document.body.appendChild(div);

            div.hidden = false;
            div.style.left = {x} - 10 + 'px';
            div.style.top = {y} - 10 + 'px';

            setTimeout(() => {{
                div.hidden = true;
            }}, 2000);
        }}
    """
        )
        # Wait for user to see cursor
        time.sleep(1)

    def click_at(self, x:int, y:int):
        self.highlight_mouse(x, y)
        self._page.mouse.click(x, y)
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        return self.current_state()
    
    def hover_at(self, x:int, y:int):
        self.highlight_mouse(x, y)
        self._page.mouse.move(x, y)
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        return self.current_state()
    
    def key_combination(self, keys: list[str]) -> EnvState:
        # Normalize all keys to the Playwright compatible version.
        keys = [PLAYWRIGHT_KEY_MAP.get(k.lower(), k) for k in keys]

        for key in keys[:-1]:
            self._page.keyboard.down(key)

        self._page.keyboard.press(keys[-1])

        for key in reversed(keys[:-1]):
            self._page.keyboard.up(key)

        return self.current_state()

    def type_text_at(
        self,
        x: int,
        y: int,
        text: str,
        press_enter: bool = False,
        clear_before_typing: bool = True,
    ) -> EnvState:
        self.highlight_mouse(x, y)
        self._page.mouse.click(x, y)
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)

        if clear_before_typing:
            self.key_combination(["Control", "A"])
            self.key_combination(["Delete"])

        self._page.keyboard.type(text)
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)

        if press_enter:
            self.key_combination(["Enter"])
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        return self.current_state()
    
    def screen_size(self) -> tuple[int, int]:
        viewport_size = self._page.viewport_size
        # If available, try to take the local playwright viewport size.
        if viewport_size:
            return viewport_size["width"], viewport_size["height"]
        # If unavailable, fall back to the original provided size.
        return self._screen_size
    
    def _horizontal_document_scroll(
        self, direction: Literal["left", "right"]
    ) -> EnvState:
        # 50% scroll
        horizontal_scroll_amount = self.screen_size()[0] // 2
        if direction == "left":
            sign = "-"
        else:
            sign = ""
        scroll_argument = f"{sign}{horizontal_scroll_amount}"
        # JS scroll
        self._page.evaluate(f"window.scrollBy({scroll_argument}, 0); ")
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        return self.current_state()
    
    def scroll_document(
        self, direction: Literal["up", "down", "left", "right"]
    ) -> EnvState:
        if direction == "down":
            return self.key_combination(["PageDown"])
        elif direction == "up":
            return self.key_combination(["PageUp"])
        elif direction in ("left", "right"):
            return self._horizontal_document_scroll(direction)
        else:
            raise ValueError("Unsupported direction: ", direction)
    
    def scroll_at(
        self,
        x: int,
        y: int,
        direction: Literal["up", "down", "left", "right"],
        magnitude: int = 800,
    ) -> EnvState:
        self.highlight_mouse(x, y)

        self._page.mouse.move(x, y)
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)

        dx = 0
        dy = 0
        if direction == "up":
            dy = -magnitude
        elif direction == "down":
            dy = magnitude
        elif direction == "left":
            dx = -magnitude
        elif direction == "right":
            dx = magnitude
        else:
            raise ValueError("Unsupported direction: ", direction)

        self._page.mouse.wheel(dx, dy)
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        return self.current_state()
    
    def wait_5_seconds(self) -> EnvState:
        time.sleep(5)
        return self.current_state()

    def go_back(self) -> EnvState:
        self._page.go_back()
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        return self.current_state()

    def go_forward(self) -> EnvState:
        self._page.go_forward()
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        return self.current_state()

    def search(self) -> EnvState:
        return self.navigate(self._search_url)

    def navigate(self, url: str) -> EnvState:
        normalized_url = url
        if not normalized_url.startswith(("http://", "https://")):
            normalized_url = "https://" + normalized_url
        self._page.goto(normalized_url, wait_until='commit')
        self.wait_5_seconds()
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        return self.current_state()
    
    def drag_and_drop(
        self, x: int, y: int, destination_x: int, destination_y: int
    ) -> EnvState:
        self.highlight_mouse(x, y)
        self._page.mouse.move(x, y)
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        self._page.mouse.down()
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)

        self.highlight_mouse(destination_x, destination_y)
        self._page.mouse.move(destination_x, destination_y)
        self._page.wait_for_load_state(state="commit")
        time.sleep(5)
        self._page.mouse.up()
        return self.current_state()
    
    