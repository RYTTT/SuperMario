# Gravity Shift

A 2D side-scrolling platformer with an anti-gravity mechanic.

## Requirements
Python 3.11+
pygame>=2.5.0

## Setup
```bash
pip install -r requirements.txt
python main.py
```

## Controls
- Left Arrow / A: move left
- Right Arrow / D: move right
- Space: jump
- G: flip gravity
- R: restart level
- Esc: quit

## Packaging
To build an executable:
```bash
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```
