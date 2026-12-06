# AR Hand Gesture Control

Real-time hand gesture detection for lightweight Augmented Reality (AR) interaction using pure Python, OpenCV, and the MediaPipe HandLandmarker Tasks API.

This case study compares two geometric gesture-classification methods on 21 MediaPipe hand landmarks:
1. **Distance Mode (Baseline):** 2D Euclidean pixel distances with static thresholds.
2. **Angle Mode (Improved):** Scale-invariant joint angles via `math.atan2`, a 40° extended/curled dead zone, and a 3-frame temporal debounce filter.

## Features
- **Real-time 21-landmark hand tracking** from a standard webcam feed via `models/hand_landmarker.task`.
- **5-gesture state machine** controlling a virtual 3D wireframe cube rendered purely with OpenCV (`cv2.line`) and 3D rotation matrices:
  - **Spawn** (`SPAWN_ITEM`): Index finger up → spawns the 3D cube at the fingertip.
  - **Move** (`MOVE_ITEM`): Index + Middle finger up (enter cube bounds to grab) → drags the cube smoothly.
  - **Rotate** (`ROTATE_ITEM`): Index + Middle + Thumb up (enter cube bounds to grab) → rotates the 3D cube around the X and Y axes.
  - **Resize** (`RESIZE_ITEM`): Index + Thumb pinch → smoothly scales the cube using relative-ratio scaling and exponential moving average (EMA) smoothing.
  - **Delete** (`DELETE_ITEM`): Closed fist → removes the cube.
- **Live Side-by-Side Comparison & HUD:** Toggle between `ANGLE` and `DISTANCE` mode on the fly while monitoring live FPS, Min/Max FPS, active mode, and detected gesture.

## Project Structure
```text
ar_hand_gesture_control/
├── assets/
│   ├── hand-fist-landmarking.jpg
│   └── hand-landmarks.png
├── models/
│   └── hand_landmarker.task
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── math_functions.py
│   ├── angle_gestures.py
│   └── distance_gestures.py
├── .gitignore
├── requirements.txt
├── README.md
└── main.py
```

## Prerequisites
- **Python 3.10+** *(uses `match/case` and `float | None` union type syntax; tested on Python 3.14)*
- **Webcam** (built-in or USB)
- **Git** (optional, for cloning)

## Setup & Running From Scratch

### 1. Clone the Repository
```bash
git clone https://github.com/Sukant-Rajkarnikar/ar_hand_gesture_control.git
cd ar_hand_gesture_control
```

### 2. Create & Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If PowerShell blocks script activation, run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once, or run `.\venv\Scripts\python.exe` directly without activating.)*

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verify the MediaPipe Model File
The pre-trained model `models/hand_landmarker.task` is already included in this repository. If it is ever missing, download it manually into `models/`:
```bash
curl -L -o models/hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
```

### 5. Run the Application
```bash
python main.py
```
*(Make sure to run this command from the `ar_hand_gesture_control/` root directory so `models/hand_landmarker.task` resolves correctly.)*

## Controls
### Keyboard
| Key | Action |
| :--- | :--- |
| `m` | Toggle between **ANGLE** and **DISTANCE** detection modes (resets FPS counters) |
| `r` | Reset Min / Max FPS counters |
| `q` | Quit |

### Hand Gestures
| Gesture | Pose | Action |
| :--- | :--- | :--- |
| **Spawn** | Index finger up | Spawns 3D wireframe cube at fingertip |
| **Move** | Index + Middle up (thumb tucked) | Enter cube bounds to grab and drag |
| **Rotate** | Index + Middle + Thumb up | Enter cube bounds to grab and rotate in 3D |
| **Resize** | Index + Thumb open (other 3 curled) | Dynamically scale cube size |
| **Delete** | Closed fist | Deletes active cube |

## Troubleshooting
- **Black screen or webcam does not open:** Ensure no other app (Zoom, Teams, browser) is using the camera. If you have multiple cameras, change `CAMERA_INDEX = 0` to `1` in `src/config.py`.
- **`FileNotFoundError` for `hand_landmarker.task`:** Confirm you are running `python main.py` from inside the `ar_hand_gesture_control/` directory and that `models/hand_landmarker.task` exists.
- **Tuning gesture sensitivity:** All angle thresholds, distance thresholds, smoothing (`ZOOM_SMOOTHING_ALPHA`), debounce frames (`GESTURE_DEBOUNCE_FRAMES`), and rotation sensitivity (`ROTATION_SENSITIVITY`) can be adjusted in `src/config.py`.

## References & Licenses
- **MediaPipe Hands:** Zhang, F., Bazarevsky, V., Vakunov, A., Tkachenka, A., Sung, G., Chang, C.-L., & Grundmann, M. (2020). *MediaPipe Hands: On-device Real-time Hand Tracking*. arXiv:2006.10214.
- **MediaPipe & `hand_landmarker.task`:** Licensed under the Apache License 2.0.
- **OpenCV (`opencv-python`):** Licensed under the Apache License 2.0.
- **NumPy (`numpy`):** Licensed under the BSD 3-Clause License.
