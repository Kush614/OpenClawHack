import os
import base64
import mimetypes
import requests
import time

API_KEY = os.environ.get("DASHSCOPE_API_KEY", "")
BASE_URL = "https://dashscope-intl.aliyuncs.com/api/v1"
VID_SUBMIT = f"{BASE_URL}/services/aigc/video-generation/video-synthesis"
TASK_POLL  = f"{BASE_URL}/tasks/{{task_id}}"

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}",
    "X-DashScope-Async": "enable"
}

# ─────────────────────────────────────────────────────────────
# Encode local PNG to base64 data URI for the API
# ─────────────────────────────────────────────────────────────
def encode_image(path):
    mime, _ = mimetypes.guess_type(path)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


# ─────────────────────────────────────────────────────────────
# Cinematic ad prompt — full story arc in one video
# start.png = innocent OpenClaw in the lab (first frame)
# end.png   = powerful AI guardian (implied by prompt arc)
# ─────────────────────────────────────────────────────────────
VIDEO_PROMPT = (
    "Cinematic advertisement for OpenClaw AI. "

    "SHOT 1 [0-3s]: Continue from the first frame. "
    "The small friendly OpenClaw mascot stands in a cozy futuristic lab, "
    "holographic screens glow softly around it, warm pastel lighting, "
    "slow cinematic zoom in on its glowing blue eyes, "
    "feeling of innocence and wonder, Pixar-quality 3D animation. "

    "SHOT 2 [3-6s]: The lab transforms — screens multiply and expand, "
    "data streams begin flowing like rivers of light, "
    "the mascot looks around with growing curiosity and excitement, "
    "camera pulls back dramatically to reveal the scale of the digital world. "

    "SHOT 3 [6-9s]: The mascot begins to evolve — "
    "neon energy veins pulse across its body, "
    "its edges sharpen and glow brighter, "
    "a futuristic city of connected platforms materialises behind it, "
    "dramatic cinematic lighting shift from warm pastel to electric neon. "

    "SHOT 4 [9-12s]: Full transformation complete — "
    "OpenClaw stands as a powerful high-tech AI guardian, "
    "confident heroic stance, intense glowing eyes, "
    "data streams flow like lightning around it, "
    "dark cyberpunk cityscape backdrop, epic wide-angle hero shot, "
    "ultra-detailed, dramatic rim lighting. "

    "SHOT 5 [12-15s]: Camera slowly pulls back to reveal the full scene — "
    "the guardian OpenClaw at the center of a vast digital universe, "
    "cinematic lens flare, epic orchestral energy implied, "
    "title card moment, feeling of unstoppable intelligence and control. "

    "Style: ultra-cinematic, smooth camera movements, "
    "professional advertisement quality, vibrant color grading, "
    "seamless transitions between shots, 16:9 widescreen."
)

NEGATIVE_PROMPT = (
    "low quality, blurry, watermark, text overlay, subtitles, "
    "bad anatomy, distorted, choppy, flickering, static"
)


def submit_video(img_b64):
    payload = {
        "model": "wan2.6-i2v-flash",
        "input": {
            "prompt": VIDEO_PROMPT,
            "negative_prompt": NEGATIVE_PROMPT,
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

    print("Submitting video generation task...")
    r = requests.post(VID_SUBMIT, headers=HEADERS, json=payload, timeout=60)

    if r.status_code == 200:
        data = r.json()
        task_id = data.get("output", {}).get("task_id")
        print(f"Task submitted. ID: {task_id}")
        return task_id
    else:
        print(f"Submit failed {r.status_code}: {r.text}")
        return None


def poll_video(task_id):
    poll_url = TASK_POLL.format(task_id=task_id)
    poll_headers = {"Authorization": f"Bearer {API_KEY}"}

    print("Polling for result (this takes 3-8 minutes, polling every 15s)...")
    for attempt in range(50):
        time.sleep(15)
        r = requests.get(poll_url, headers=poll_headers, timeout=30)

        if r.status_code != 200:
            print(f"  Poll error {r.status_code}: {r.text}")
            continue

        data = r.json()
        status = data.get("output", {}).get("task_status", "")
        print(f"  [{attempt+1}] Status: {status}")

        if status == "SUCCEEDED":
            video_url = data["output"].get("video_url")
            print(f"\nVideo ready: {video_url}")
            return video_url

        elif status == "FAILED":
            print(f"Task failed: {data}")
            return None

    print("Timed out.")
    return None


def download(url, filename):
    print(f"Downloading {filename}...")
    r = requests.get(url, timeout=120)
    if r.status_code == 200:
        with open(filename, "wb") as f:
            f.write(r.content)
        print(f"Saved: {filename}")
    else:
        print(f"Download failed {r.status_code}")


if __name__ == "__main__":
    print("=" * 60)
    print("OpenClaw — Professional Ad Video Generator")
    print("Model : wan2.6-i2v-flash  |  720P  |  15s  |  multi-shot")
    print("=" * 60)

    # Encode start.png as base64 (first frame anchor)
    print("\nEncoding start.png as first frame...")
    start_b64 = encode_image("start.png")
    print(f"  Encoded ({len(start_b64)//1024}KB)")

    # Submit
    task_id = submit_video(start_b64)
    if not task_id:
        exit(1)

    # Poll
    video_url = poll_video(task_id)
    if video_url:
        download(video_url, "openclaw_ad.mp4")
        print("\n" + "=" * 60)
        print("DONE")
        print(f"  Video saved : openclaw_ad.mp4")
        print(f"  Video URL   : {video_url}")
        print("=" * 60)
    else:
        print("Video generation did not complete.")
