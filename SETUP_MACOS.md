# GazeControl — macOS Setup Guide

This guide helps you run EyeController on macOS (including Apple Silicon).

## Prerequisites

- **Python 3.8–3.11** (MediaPipe does not support 3.12+)
- **Webcam** (built-in or external)
- **macOS Accessibility permissions** (required for mouse control and hotkeys)

## Quick Start

### 1. Activate the virtual environment

```bash
cd Eye-Controlled-Mouse
source .venv/bin/activate
```

### 2. Grant Accessibility permissions

Before running, grant these permissions in **System Settings → Privacy & Security → Accessibility**:

- Add **Terminal** (or **Cursor**, if you run from the IDE)
- Add **Python** (or your IDE)

These are needed for:
- Moving the mouse cursor
- Global hotkey (Ctrl+Shift+Q to quit)

### 3. Run the application

```bash
python main.py
```

A webcam window will open, and a green cursor overlay will appear on your screen.

## Controls

| Keypress      | Action          | Description                                           |
|---------------|-----------------|-------------------------------------------------------|
| **L**         | Calibrate Left  | Blink right eye to set left-click mapping             |
| **R**         | Calibrate Right | Blink left eye to set right-click mapping             |
| **M**         | Toggle Mapping  | Swap Left/Right eye ↔ click mapping                   |
| **F7**        | Toggle Mouse    | Enable/disable cursor movement                        |
| **Q**         | Quit            | Quit from the OpenCV window                           |
| **Ctrl+Shift+Q** | Global Quit  | Force quit from anywhere                              |

## macOS-Specific Notes

- **Window title announcement** (e.g., announcing app names) is Windows-only. Cursor movement and blink-to-click work fully on macOS.
- **Text-to-speech** (pyttsx3) uses macOS `say` via NSSpeechSynthesizer. Ensure system speech is configured if you use accessibility announcements.
- **Lighting**: Use even, non-direct lighting for better eye tracking. Avoid strong backlight behind you.

## Troubleshooting

### "Operation not permitted" or mouse does not move
- Enable **Accessibility** for Terminal/Python in System Settings.
- Restart the app after granting permissions.

### Webcam not detected
- Check that another app is not using the camera.
- On macOS, grant **Camera** permission if prompted.

### Global hotkey (Ctrl+Shift+Q) does not work
- Grant **Accessibility** permissions.
- On some setups, run from a normal Terminal instead of an IDE.

## Configuration

Edit values near the top of `main.py`:

| Variable                | Default | Description                         |
|-------------------------|---------|-------------------------------------|
| `SMOOTH_ALPHA`          | 0.18    | Cursor smoothness (0=very smooth)   |
| `BLINK_RATIO_THRESHOLD` | 0.22    | Sensitivity for blink detection     |
| `BLINK_DEBOUNCE_SEC`    | 0.45    | Delay between clicks (seconds)      |

---

*Built for special-needs education and contactless interaction. Developed for use in local schools in Guwahati.*
