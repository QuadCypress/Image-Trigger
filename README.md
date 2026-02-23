# Image-on-screen → keypress

When the script sees a specific image on your screen, it presses a key.

## Setup

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Create your target image**

   - Take a **screenshot** of the exact thing you want to detect (e.g. a button, icon, notification).
   - Crop it so only that element is in the image (small and clear works best).
   - Save it in this folder as `target.png` (or change `IMAGE_PATH` in `image_trigger.py`).

## Run using |
python image_trigger.py




Edit the top of `image_trigger.py` to set:

- `IMAGE_PATH` – path to your target image
- `KEY_TO_PRESS` – key to press when the image is found (e.g. `"f"`, `"space"`, `"enter"`)
- `CHECK_INTERVAL` – how often to scan the screen (seconds)
- `CONFIDENCE` – match strictness 0–1 (e.g. `0.8` = fairly strict)
- `COOLDOWN_SECONDS` – minimum time between keypresses so it doesn’t spam

Press **Ctrl+C** to stop.