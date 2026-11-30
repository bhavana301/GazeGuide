# GazeGuide — Eye & Blink Controlled Interface

A hands-free computer control system that lets users operate their laptop or desktop using **eye movements** and **blinks**. Built with a standard webcam—no specialized hardware required.

## Why I Built This

During my sophomore year, I worked with special-needs children in local schools in Guwahati. Many of them struggled to use traditional mice and keyboards. I built this application to give them a way to control the screen using only their eyes—enabling them to learn, play, and communicate more independently.

The system is also useful as a **contactless interface**, making it suitable for environments where touch-free interaction is preferred (e.g., shared kiosks, hygienic settings, or situations like COVID-19).

## Features

- **Hands-free cursor control** — Move the mouse by moving your head (gaze tracking via webcam)
- **Blink-to-click** — Left eye blink = left click, right eye blink = right click (configurable)
- **Smooth tracking** — EMA filtering reduces jitter for stable, predictable movement
- **Visual feedback** — Large green cursor overlay so users can see where they're pointing
- **Real-time calibration** — Quick in-app setup to map your eyes to click actions
- **Accessibility announcements** — Optional voice feedback for screen regions (Windows)
- **Desktop interface** — Intended for Windows, macOS, and Linux; platform-specific permissions and compatibility require testing.

## Tech Stack

- **Python 3.8–3.11**
- **MediaPipe** — Face mesh and eye landmark detection
- **OpenCV** — Webcam capture and image processing
- **PyQt5** — Cursor overlay display
- **PyAutoGUI** — Mouse control
- **pyttsx3** — Text-to-speech for accessibility

## System architecture

```mermaid
flowchart LR
    A[Webcam frames] --> B[OpenCV preprocessing]
    B --> C[MediaPipe Face Mesh]
    C --> D[Eye landmarks and blink ratios]
    C --> E[Cursor target estimation]
    D --> F[Frame thresholds and debounce]
    E --> G[Exponential moving average]
    F --> H[PyAutoGUI click actions]
    G --> I[PyAutoGUI cursor movement]
    I --> J[PyQt5 visual overlay]
```

### Engineering decisions

| Challenge | Implementation |
| --- | --- |
| Noisy cursor targets | Exponential moving average smoothing and a movement threshold |
| Accidental clicks | Consecutive closed/open frame thresholds and click debounce |
| User-dependent blink mapping | Guided calibration and manual mapping toggle |
| Visual feedback | Transparent, click-through PyQt5 cursor overlay in a separate process |
| User control | Pause and exit controls |

The current implementation defines a smoothing coefficient of 0.18, a blink ratio threshold of 0.22, and a click debounce interval of 0.45 seconds. These are configurable defaults, not measured accuracy or latency results.

### Evaluation and reproducibility

The repository does not currently document a controlled benchmark or user study. A useful evaluation would measure cursor target acquisition time, unintended clicks, blink recognition precision/recall, and responsiveness across lighting conditions and camera setups. Report device details, test conditions, sample counts and failure cases alongside any future measurements.

### Responsible use

This is an accessibility-oriented experimental interface, not a clinically validated assistive device. Test it in a controlled environment before relying on it for important actions. Camera recordings or participant data should only be collected with informed consent.

## Installation

### Prerequisites

- Webcam (built-in or USB)
- Python 3.8, 3.9, 3.10, or 3.11 (MediaPipe does not support 3.12+)

### Setup

```bash
# Clone the repository
git clone https://github.com/bhavana301/GazeGuide.git
cd GazeGuide

# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### macOS

On macOS, grant **Accessibility** permissions (System Settings → Privacy & Security → Accessibility) for Terminal/Python so the app can move the cursor and use global hotkeys. See [SETUP_MACOS.md](SETUP_MACOS.md) for details.

## Usage

```bash
python main.py
```

A webcam window will open, and a green cursor overlay will appear on your screen.

### Controls

| Key | Action |
|-----|--------|
| **L** | Calibrate left-click (blink right eye) |
| **R** | Calibrate right-click (blink left eye) |
| **M** | Swap left/right eye → click mapping |
| **F7** | Toggle mouse movement on/off |
| **Q** | Quit |
| **Ctrl+Shift+Q** | Force quit (global hotkey) |

### Configuration

Edit values at the top of `main.py`:

| Variable | Default | Description |
|----------|---------|-------------|
| `SMOOTH_ALPHA` | 0.18 | Cursor smoothness (lower = smoother, higher = snappier) |
| `BLINK_RATIO_THRESHOLD` | 0.22 | Blink detection sensitivity |
| `BLINK_DEBOUNCE_SEC` | 0.45 | Minimum time between clicks (good for reducing accidental double-clicks) |

For users who need more forgiving interaction (e.g., children or users with motor difficulties), increase `BLINK_DEBOUNCE_SEC` to 0.6 or higher.

## Known Limitations

- **Lighting** — Consistent, non-direct lighting works best. Harsh backlight can affect tracking.
- **Glasses** — May work, but accuracy can vary. Experiment with calibration.
- **Python compatibility** — Use the documented Python 3.8–3.11 environment for this implementation; newer interpreter support depends on the pinned dependencies.

## License

This project is released into the public domain (Unlicense). Use, modify, and distribute freely.

---

Built with care for accessibility and inclusive computing.
