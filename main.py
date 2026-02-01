from config import BUTTONS_FILE
from handlers import ButtonHandler
from graphics import Keyboard3D

def main():
    handler = ButtonHandler(BUTTONS_FILE)
    keyboard = Keyboard3D(handler)
    keyboard.run()

if __name__ == "__main__":
    main()