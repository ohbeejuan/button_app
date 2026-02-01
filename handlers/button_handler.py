import json
from pathlib import Path
from typing import Callable


class ButtonHandler:
    def __init__(self, buttons_file: Path):
        self.buttons_file = buttons_file
        self.buttons = []
        self.output_callback: Callable[[str], None] | None = None
        self.load_buttons()

    def load_buttons(self):
        try:
            with open(self.buttons_file, 'r') as f:
                data = json.load(f)
                self.buttons = data.get("buttons", [])
        except (FileNotFoundError, json.JSONDecodeError):
            self.buttons = []

    def get_buttons(self) -> list[dict]:
        return self.buttons

    def set_output_callback(self, callback: Callable[[str], None]):
        self.output_callback = callback

    def handle_press(self, button_id: str):
        for button in self.buttons:
            if button["id"] == button_id:
                output = button.get("output", "")
                if self.output_callback:
                    self.output_callback(output)
                return output
        return None