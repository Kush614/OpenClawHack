"""
Regenerate only clip 4 — mascot stays as the same animal character,
powerful but still recognisably OpenClaw, then re-stitch the full 60s ad.
"""

import os
import base64
import mimetypes
import requests
import time
import subprocess

API_KEY  = os.environ.get("DASHSCOPE_API_KEY", "")
BASE_URL = "https://dashscope-intl.aliyuncs.com/api/v1"
VID_URL  = f"{BASE_URL}/services/aigc/video-generation/video-synthesis"
TASK_URL = f"{BASE_URL}/tasks/{{task_id}}"

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}",
    "X-DashScope-Async": "enable"
}

NEGATIVE = (
    "low quality, blurry, watermark, text overlay, subtitles, "
    "bad anatomy, distorted, choppy, flickering, static, ugly, "
    "human, person, robot, different character, changed mascot"
)

# Key fix: explicitly anchor the mascot as the SAME animal from the reference frame.
# No transformation of the creature itself — it's still the same mascot, just in an epic setting.
CLIP4_PROMPT = (
    "Continue from the first frame. The exact same OpenClaw mascot animal character "
    "from the first frame — same body, same face, same glowing blue eyes, same creature — "
    "must remain the clear hero of every shot. Do not change the mascot's appearance. "

    "CINEMATIC ADVERTISEMENT — CLIP 4: DOMINANCE. "
    "The OpenClaw mascot animal stands tall and confident at the center of a vast glowing "
    "digital universe, its original form intact — soft rounded body, glowing blue eyes, "
    "the same beloved creature from the start, now radiating power and intelligence. "
    "Neon energy aura pulses gently around it without changing its shape. "
    "The cyberpunk city of connected platforms glows behind it in the distance. "
    "Gmail, WhatsApp, Discord, and Telegram icons orbit the mascot like loyal satellites. "
    "Data streams flow like rivers of light around the mascot. "
    "The camera performs a slow majestic 360-degree orbit around the mascot, "
    "always keeping it front and center, large and prominent in frame. "
    "Dramatic rim lighting highlights the mascot's original features. "
    "Volumetric god rays pierce through glowing data clouds behind it. "
    "The mascot looks directly into the camera with its glowing blue eyes — "
    "a powerful, intimate moment of connection. "
    "Final frame: mascot in heroic pose, same animal, same character, "
    "surrounded by the four app icons, looking proud and unstoppable. "
    "Pixar-quality 3D animation, ultra-cinematic, professional world-class advertisement, "
    "16:9 widescreen, ultra-detailed, same mascot character throughout."
)


def encode_image(path):
    mime, _ = mimetypes.guess_type(path)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def submit_clip(img_b64, prompt):
    payload = {
        "model": "wan2.6-i2v-flash",
        "input": {
            "prompt": prompt,
            "negative_prompt": NEGATIVE,
            "img_url": img_b64
        },
        "parameters": {
            "resolution": "720P",
            "duration": 15,
            "shot_type": "multi",
            "prompt_extend": True,
            "watermark": False
        }
    }
    print("Submitting clip 4...")
    r = requests.post(VID_URL, headers=HEADERS, json=payload, timeout=60)
    if r.status_code == 200:
        task_id = r.json().get("output", {}).get("task_id")
        print(f"  Task ID: {task_id}")
        return task_id
    print(f"  Submit failed {r.status_code}: {r.text}")
    return None


def poll_clip(task_id):
    poll_url = TASK_URL.format(task_id=task_id)
    poll_headers = {"Authorization": f"Bearer {API_KEY}"}
    print("  Polling (up to ~10 min)...")
    for attempt in range(50):
        time.sleep(15)
        r = requests.get(poll_url, headers=poll_headers, timeout=30)
        if r.status_code != 200:
            continue
        data = r.json()
        status = data.get("output", {}).get("task_status", "")
        print(f"  [{attempt+1}] {status}")
        if status == "SUCCEEDED":
            return data["output"].get("video_url")
        elif status == "FAILED":
            print(f"  FAILED: {data}")
            return None
    print("  Timed out.")
    return None


def download_file(url, path):
    r = requests.get(url, timeout=120)
    if r.status_code == 200:
        with open(path, "wb") as f:
            f.write(r.content)
        print(f"  Saved: {path}")
        return True
    print(f"  Download failed {r.status_code}")
    return False


def stitch_clips(clip_paths, output_path):
    list_file = "clips_list.txt"
    with open(list_file, "w") as f:
        for p in clip_paths:
            f.write(f"file '{p}'\n")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", output_path]
    print(f"\nStitching into {output_path}...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  Done: {output_path}")
        return True
    print(f"  ffmpeg error: {result.stderr}")
    return False


if __name__ == "__main__":
    print("=" * 60)
    print("Regenerating Clip 4 — mascot stays as original animal")
    print("=" * 60)

    # Use the last frame of clip 3 as the anchor (same as before)
    first_frame = "frame_after_clip_03_transformation.jpg"
    if not os.path.exists(first_frame):
        print(f"ERROR: {first_frame} not found. Run generate_60s_ad.py first.")
        exit(1)

    print(f"\nFirst frame: {first_frame}")
    img_b64 = encode_image(first_frame)
    print(f"Encoded: {len(img_b64)//1024}KB")

    task_id = submit_clip(img_b64, CLIP4_PROMPT)
    if not task_id:
        exit(1)

    video_url = poll_clip(task_id)
    if not video_url:
        exit(1)

    print(f"\n  URL: {video_url}")

    # Back up old clip 4 and save new one
    if os.path.exists("clip_04_dominance.mp4"):
        os.rename("clip_04_dominance.mp4", "clip_04_dominance_old.mp4")
        print("  Old clip 4 backed up as clip_04_dominance_old.mp4")

    if download_file(video_url, "clip_04_dominance.mp4"):
        # Re-stitch all 4 clips
        clips = [
            "clip_01_origin.mp4",
            "clip_02_connection.mp4",
            "clip_03_transformation.mp4",
            "clip_04_dominance.mp4"
        ]
        missing = [c for c in clips if not os.path.exists(c)]
        if missing:
            print(f"\nMissing clips: {missing} — cannot stitch.")
        else:
            stitch_clips(clips, "openclaw_60s_ad_v2.mp4")
            print("\n" + "=" * 60)
            print("FINAL AD READY: openclaw_60s_ad_v2.mp4")
            print("=" * 60)
