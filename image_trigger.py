"""
Watch the screen for multiple target images; when one is found, press its corresponding key.
Uses mss (fast capture) + OpenCV (fast match) for low latency.
"""

import threading
import time
import pyautogui
import cv2
import numpy as np
import mss
import tkinter as tk

# --- CONFIG: change these ---
# List of (image_file, key_to_press). When image is detected, that key is pressed.
IMAGE_KEY_MAP = [
    ("F_target.png", "f"),
    ("E_target.png", "e"),
    ("R_target.png", "r"),
    ("T_target.png", "t"),
    ("G_target.png", "g"),
]

# Set to None to scan full screen. Otherwise scan only this region (faster).
# 800×692 centered on 2560×1440. Adjust left/top if your area differs.
SCAN_REGION = {"left": 880, "top": 500, "width": 800, "height": 692}

# Draw an outlined box on screen showing the scan region (only when SCAN_REGION is set).
SHOW_SCAN_BOX = True
SCAN_BOX_COLOR = "#00ff00"   # Lime green; use any hex color
SCAN_BOX_WIDTH = 3          # Outline thickness in pixels
CONFIDENCE = 0.9    # Match strictness 0–1 (higher = must match more closely)
COOLDOWN_SECONDS = 0.005  # Min time between keypresses per key


def load_templates(image_key_map):
    """Load all template images (grayscale). Returns list of (template_gray, key)."""
    templates = []
    for image_path, key in image_key_map:
        img = cv2.imread(image_path)
        if img is None:
            raise FileNotFoundError(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        templates.append((gray, key))
    return templates


def capture_screen_gray(sct, region=None):
    """Grab screen (or region) and return grayscale numpy array. Reuses sct for speed."""
    mon = region if region is not None else sct.monitors[0]
    screenshot = sct.grab(mon)
    frame = np.array(screenshot)[:, :, :3]
    return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)


def find_template(screen_gray, template_gray, threshold):
    """Return (x, y) if template found above threshold, else None."""
    res = cv2.matchTemplate(screen_gray, template_gray, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
    if max_val >= threshold:
        return max_loc
    return None


def run_scan_box_overlay(region, color, line_width):
    """Draw a borderless, always-on-top window showing an outlined box for the scan region."""
    r = region
    root = tk.Tk()
    root.title("")
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.geometry(f"{r['width']}x{r['height']}+{r['left']}+{r['top']}")
    # Transparent background: one color is made invisible
    root.configure(bg="#010101")
    root.wm_attributes("-transparentcolor", "#010101")

    canvas = tk.Canvas(root, width=r["width"], height=r["height"], bg="#010101", highlightthickness=0)
    canvas.pack(fill=tk.BOTH, expand=True)
    # Outline rectangle (inset by half line width so border is fully visible)
    pad = line_width // 2
    canvas.create_rectangle(
        pad, pad, r["width"] - pad, r["height"] - pad,
        outline=color, width=line_width, fill=""
    )
    root.mainloop()


def main():
    if not IMAGE_KEY_MAP:
        print("Error: IMAGE_KEY_MAP is empty. Add (image_path, key) pairs.")
        return

    try:
        templates = load_templates(IMAGE_KEY_MAP)
    except FileNotFoundError as e:
        print(f"Error: Could not find image file {e}")
        return

    last_press = {key: 0 for _, key in IMAGE_KEY_MAP}

    print("Watching for images → keys:")
    for path, key in IMAGE_KEY_MAP:
        print(f"  {path} → '{key}'")
    if SCAN_REGION:
        print(f"Scan region: {SCAN_REGION}")
    print("(Ctrl+C to stop)\n")

    if SHOW_SCAN_BOX and SCAN_REGION:
        overlay = threading.Thread(
            target=run_scan_box_overlay,
            args=(SCAN_REGION, SCAN_BOX_COLOR, SCAN_BOX_WIDTH),
            daemon=True,
        )
        overlay.start()
        time.sleep(0.3)  # Let the overlay window appear

    # Reuse one mss context – no sleep; run as fast as possible
    with mss.mss() as sct:
        while True:
            try:
                screen_gray = capture_screen_gray(sct, SCAN_REGION)

                for template_gray, key in templates:
                    loc = find_template(screen_gray, template_gray, CONFIDENCE)
                    if loc is not None:
                        now = time.time()
                        if now - last_press[key] >= COOLDOWN_SECONDS:
                            pyautogui.press(key)
                            last_press[key] = now
                            print(f"Found → pressed '{key}'")

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
                break


if __name__ == "__main__":
    main()
