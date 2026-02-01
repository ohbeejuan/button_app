import tkinter as tk
from handlers import ButtonHandler


class MainWindow:
    def __init__(self, handler: ButtonHandler):
        self.handler = handler
        self.window = tk.Tk()
        self.combo = []
        self.combo_timeout = 100  # milliseconds between keys to count as combo
        self.last_key_time = 0
        self.pending_display = None
        self._setup_window()
        self._create_widgets()
        self._bind_handler()
        self._bind_keys()

    def _setup_window(self):
        from config import WINDOW_TITLE, WINDOW_SIZE
        self.window.title(WINDOW_TITLE)
        self.window.geometry(WINDOW_SIZE)

    def _create_widgets(self):
        from config import FONT_FAMILY, FONT_SIZE

        self.output_label = tk.Label(
            self.window,
            text="Press any key!",
            font=(FONT_FAMILY, FONT_SIZE),
            pady=20
        )
        self.output_label.pack(expand=True)

    def _bind_handler(self):
        self.handler.set_output_callback(self._add_to_combo)

    def _bind_keys(self):
        self.window.bind("<KeyPress>", self._on_key_press)

    def _on_key_press(self, event):
        current_time = event.time

        # If too much time passed, reset combo
        if current_time - self.last_key_time > self.combo_timeout:
            self.combo = []

        self.last_key_time = current_time

        # Cancel pending display
        if self.pending_display:
            self.window.after_cancel(self.pending_display)

        # Get key output
        key = event.keysym.lower()
        button_id = f"btn_{key}"
        result = self.handler.handle_press(button_id)

        if result is None:
            self._add_to_combo(event.keysym)

        # Schedule display after timeout
        self.pending_display = self.window.after(self.combo_timeout, self._display_combo)

    def _add_to_combo(self, text: str):
        self.combo.append(text)
        self._update_display()

    def _update_display(self):
        display_text = " + ".join(self.combo)
        self.output_label.config(text=display_text)

    def _display_combo(self):
        # Final display, then reset
        self._update_display()
        self.combo = []

    def run(self):
        self.window.mainloop()