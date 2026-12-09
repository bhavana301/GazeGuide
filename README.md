# GazeGuide — Webcam-Based Hands-Free Interaction

A webcam-driven desktop interface that maps head orientation to cursor position and deliberate single-eye winks to mouse clicks. I originally built this after working with children who had difficulty using a conventional mouse and keyboard.

The engineering challenge is distinguishing intentional input from ordinary blinking, tracking loss and noisy movement. A false click can be more disruptive than a missed gesture.

## Interaction architecture

```mermaid
flowchart LR
  A[Webcam] --> B[MediaPipe landmarks]
  B --> C[Head orientation]
  B --> D[Eyelid ratios]
  C --> E[Time-based EMA and deadband]
  D --> F[Unilateral wink state machine]
  E --> G[PyAutoGUI cursor]
  F --> H[Click on release]
  G --> I[Optional PyQt overlay]
```

- **Release-triggered wink recognition:** requires a stable open state, a unilateral closure of bounded duration, an open opposite eye and a global cooldown. Bilateral closures and tracking gaps cancel pending gestures.
- **Time-based cursor filtering:** the exponential smoothing coefficient depends on elapsed time, not frame count. The movement deadband is measured from the last emitted position so small movements can accumulate.
- **Fail-closed controls:** starts paused; pause, missing landmarks and invalid geometry block mouse actions. Calibration runs with pointer actions disabled. PyAutoGUI's corner failsafe remains enabled.
- **Hardware separation:** camera, MediaPipe and desktop controls are initialized only at runtime. The interaction module and tests require no webcam, display or third-party dependencies.

The cursor uses head orientation estimated from facial landmarks, not calibrated iris-to-screen gaze estimation. The optional overlay runs in a separate process.

## Reproduce the interaction tests

```sh
python -m unittest discover -s tests -v
```

The synthetic timestamp sequences cover deliberate winks, staggered bilateral blinks, short noise, prolonged closure, tracking gaps, pause, cooldown, hysteresis, cursor filtering and calibration ambiguity. They validate the interaction policy, not camera recognition accuracy or clinical efficacy.

## Run the desktop interface

Use Python 3.11 and a webcam. Install the legacy MediaPipe Face Mesh dependency and desktop packages:

```sh
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

On Windows, activate with `.venv\\Scripts\\activate`. On macOS grant camera and Accessibility permission to the terminal or Python process. Linux desktop permission and display-server compatibility vary; use a supported graphical session.

| Control | Action |
| --- | --- |
| P / F7 | Enable or pause both cursor movement and clicks |
| L / R | Calibrate left/right wink mapping; remain paused after calibration |
| M | Swap mapping |
| Q / Ctrl+Shift+Q | Exit |

P and Q work in the camera window; global hotkeys are best effort. Use `--camera 1` for another camera or `--no-overlay` to disable the visual cursor overlay.

## Evaluation boundary

The checked-in tests exercise the control logic using synthetic inputs. Real-camera precision/recall, target acquisition time, false clicks per minute, lighting robustness and cross-platform behavior require device testing. This is an experimental accessibility interface, not a clinically validated assistive device. Keep a conventional input method available during setup.

[Interaction implementation](interaction.py) · [Desktop adapter](main.py) · [Regression tests](tests/test_interaction.py) · [License](LICENSE)
