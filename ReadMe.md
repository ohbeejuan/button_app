# 3D Keyboard Visualizer

A Python application that displays a 3D keyboard that responds to keypresses in real-time with combo detection.

## Features

- 3D rendered keyboard using OpenGL
- Keys physically press down when typed
- Combo system shows rapid keypresses with `+` between them
- Customizable key outputs via JSON config
- Rotatable camera (drag mouse)
- Zoomable (scroll wheel)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/ohbeejuan/button_app.git
cd button_app
```

2. Create a virtual environment:
```bash
python -m venv .venv
```

3. Activate it:
- Windows: `.venv\Scripts\activate`
- Mac/Linux: `source .venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage
```bash
python main.py
```

### Controls

- **Type** - Keys light up and press down
- **Drag mouse** - Rotate camera
- **Scroll** - Zoom in/out
- **Triple-press ESC** - Exit

## Configuration

Edit `data/buttons.json` to customize key outputs.

## Project Structure
```
button_app/
├── main.py
├── config.py
├── requirements.txt
├── data/
│   └── buttons.json
├── handlers/
│   ├── __init__.py
│   └── button_handler.py
├── graphics/
│   ├── __init__.py
│   └── keyboard_3d.py
└── ui/
    ├── __init__.py
    └── main_window.py
```