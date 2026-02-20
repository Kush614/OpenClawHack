"""
OpenClaw — 60-Second World-Class Ad Generator
Strategy: 4 x 15s clips via wan2.6-i2v-flash, stitched with ffmpeg
Each clip uses the previous clip's last frame as its first frame for continuity.
"""

import os
import base64
import mimetypes
import requests
import time
import subprocess

API_KEY   = os.environ.get("DASHSCOPE_API_KEY", "")
BASE_URL  = "https://dashscope-intl.aliyuncs.com/api/v1"
VID_URL   = f"{BASE_URL}/services/aigc/video-generation/video-synthesis"
TASK_URL  = f"{BASE_URL}/tasks/{{task_id}}"
IMG_URL   = f"{BASE_URL}/services/aigc/multimodal-generation/generation"

HEADERS_VID = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}",
    "X-DashScope-Async": "enable"
}
HEADERS_IMG = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

NEGATIVE = (
    "low quality, blurry, watermark, text overlay, subtitles, "
    "bad anatomy, distorted, choppy, flickering, static, ugly"
)

# ─────────────────────────────────────────────────────────────
# 4 CINEMATIC SCENES — each 15s, together = 60s world-class ad
# ─────────────────────────────────────────────────────────────
CLIPS = [
    {
        "name": "clip_01_origin",
        "prompt": (
            "Continue from the first frame. "
            "CINEMATIC ADVERTISEMENT — CLIP 1: ORIGIN. "
            "A small friendly AI mascot called OpenClaw stands alone in a vast, "
            "beautifully lit futuristic laboratory. "
            "Holographic screens float gently around it displaying flowing data. "
            "Warm pastel lighting, soft glowing blue eyes full of wonder. "
            "The camera begins a slow, majestic zoom in toward the mascot's face. "
            "Particles of light drift through the air like digital fireflies. "
            "The mascot tilts its head curiously, a gentle smile forming. "
            "The atmosphere is cozy, magical, full of possibility. "
            "Pixar-quality 3D animation, cinematic depth of field, "
            "orchestral swell implied, feeling of a new beginning. "
            "16:9 widescreen, ultra-high detail, professional advertisement quality."
        )
    },
    {
        "name": "clip_02_connection",
        "prompt": (
            "Continue from the first frame. "
            "CINEMATIC ADVERTISEMENT — CLIP 2: CONNECTION. "
            "OpenClaw mascot reaches out and holographic portals open around it — "
            "a glowing red Gmail envelope flies in and orbits the mascot, "
            "a green WhatsApp bubble materialises with a satisfying chime effect, "
            "a purple Discord portal opens with energy sparks, "
            "a blue Telegram paper plane soars gracefully into frame. "
            "Each app icon is beautifully rendered, glowing with life. "
            "The mascot spins with delight as all four platforms connect to it "
            "via streams of light, forming a constellation of connectivity. "
            "Camera sweeps around the mascot in a dramatic arc. "
            "Vibrant neon colors against a deep space-like dark background. "
            "Cinematic slow-motion moments, particles exploding outward. "
            "Professional advertisement quality, 16:9 widescreen, ultra-detailed."
        )
    },
    {
        "name": "clip_03_transformation",
        "prompt": (
            "Continue from the first frame. "
            "CINEMATIC ADVERTISEMENT — CLIP 3: TRANSFORMATION. "
            "The OpenClaw mascot begins a dramatic evolution sequence. "
            "Neon energy veins pulse and spread across its body like lightning. "
            "Its soft rounded form sharpens — edges glow with electric intensity. "
            "The lab environment shatters away to reveal a vast futuristic cyberpunk city "
            "of connected digital platforms stretching to the horizon. "
            "Data streams flow like rivers of lightning through the sky. "
            "The mascot rises upward, growing more powerful with each second. "
            "Dramatic lighting shift from warm pastel to electric neon blue and purple. "
            "Camera pulls back in a sweeping crane shot revealing the epic scale. "
            "Cinematic lens flares, shockwave ripples of energy. "
            "Epic orchestral climax implied, ultra-cinematic, 16:9 widescreen."
        )
    },
    {
        "name": "clip_04_dominance",
        "prompt": (
            "Continue from the first frame. "
            "CINEMATIC ADVERTISEMENT — CLIP 4: DOMINANCE. "
            "OpenClaw stands as a fully transformed powerful AI guardian "
            "at the center of a vast digital universe. "
            "Confident heroic stance, intense glowing eyes radiating intelligence. "
            "The cyberpunk city of connected platforms glows behind it. "
            "Gmail, WhatsApp, Discord, and Telegram icons orbit it like planets. "
            "Data streams flow like lightning in every direction. "
            "The camera performs a slow epic 360-degree orbit around the guardian. "
            "Dramatic rim lighting, volumetric god rays pierce through the data clouds. "
            "The scene gradually widens to reveal the full digital universe. "
            "Final frame: the guardian looks directly into the camera with glowing eyes, "
            "a moment of connection — powerful, intelligent, unstoppable. "
            "Cinematic black letterbox bars, epic orchestral finale implied. "
            "Ultra-detailed, professional world-class advertisement, 16:9 widescreen."
        )
    }
]


# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────

def encode_image(path):
    mime, _ = mimetypes.guess_type(path)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def extract_last_frame(video_path, frame_path):
    """Extract the last frame of a video using ffmpeg."""
    cmd = [
        "ffmpeg", "-y",
        "-sseof", "-0.1",
        "-i", video_path,
        "-vframes", "1",
        "-q:v", "2",
        frame_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ffmpeg error: {result.stderr}")
        return False
    return os.path.exists(frame_path)


def submit_clip(img_b64, prompt, clip_name):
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
    print(f"\n[{clip_name}] Submitting...")
    r = requests.post(VID_URL, headers=HEADERS_VID, json=payload, timeout=60)
    if r.status_code == 200:
        task_id = r.json().get("output", {}).get("task_id")
        print(f"  Task ID: {task_id}")
        return task_id
    else:
        print(f"  Submit failed {r.status_code}: {r.text}")
        return None


def poll_clip(task_id, clip_name):
    poll_url = TASK_URL.format(task_id=task_id)
    poll_headers = {"Authorization": f"Bearer {API_KEY}"}
    print(f"  Polling (up to ~10 min)...")
    for attempt in range(50):
        time.sleep(15)
        r = requests.get(poll_url, headers=poll_headers, timeout=30)
        if r.status_code != 200:
            print(f"  Poll error {r.status_code}")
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
    """Concatenate all clips into one 60s video using ffmpeg."""
    list_file = "clips_list.txt"
    with open(list_file, "w") as f:
        for p in clip_paths:
            f.write(f"file '{p}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-c", "copy",
        output_path
    ]
    print(f"\nStitching {len(clip_paths)} clips into {output_path}...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  Final video saved: {output_path}")
        return True
    else:
        print(f"  ffmpeg stitch error: {result.stderr}")
        return False


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────

def main():
    print("=" * 65)
    print("OpenClaw — 60-Second World-Class Ad")
    print("4 clips × 15s | wan2.6-i2v-flash | 720P | multi-shot")
    print("=" * 65)

    clip_files = []
    current_frame_path = "start.png"  # first clip anchors to start.png

    for i, clip in enumerate(CLIPS):
        clip_name = clip["name"]
        clip_file = f"{clip_name}.mp4"

        # Skip if already generated (resume support)
        if os.path.exists(clip_file):
            print(f"\n[{clip_name}] Already exists, skipping generation.")
            clip_files.append(clip_file)
            # Extract last frame for next clip
            next_frame = f"frame_after_{clip_name}.jpg"
            if not os.path.exists(next_frame):
                extract_last_frame(clip_file, next_frame)
            current_frame_path = next_frame
            continue

        # Encode current first frame
        print(f"\n[{clip_name}] Encoding first frame: {current_frame_path}")
        img_b64 = encode_image(current_frame_path)
        print(f"  Size: {len(img_b64)//1024}KB")

        # Submit and poll
        task_id = submit_clip(img_b64, clip["prompt"], clip_name)
        if not task_id:
            print(f"  SKIPPING {clip_name} — submit failed.")
            continue

        video_url = poll_clip(task_id, clip_name)
        if not video_url:
            print(f"  SKIPPING {clip_name} — generation failed.")
            continue

        # Download clip
        if download_file(video_url, clip_file):
            clip_files.append(clip_file)
            print(f"  URL: {video_url}")

            # Extract last frame for next clip's first frame
            if i < len(CLIPS) - 1:
                next_frame = f"frame_after_{clip_name}.jpg"
                print(f"  Extracting last frame → {next_frame}")
                if extract_last_frame(clip_file, next_frame):
                    current_frame_path = next_frame
                else:
                    print("  Could not extract frame, using start.png as fallback")
                    current_frame_path = "start.png"

    # Stitch all clips
    print(f"\n{'='*65}")
    print(f"Generated {len(clip_files)}/4 clips")

    if len(clip_files) == 4:
        stitch_clips(clip_files, "openclaw_60s_ad.mp4")
        print("\n" + "=" * 65)
        print("FINAL AD READY: openclaw_60s_ad.mp4")
        print("=" * 65)
    elif len(clip_files) > 0:
        stitch_clips(clip_files, "openclaw_partial_ad.mp4")
        print(f"\nPartial ad saved: openclaw_partial_ad.mp4 ({len(clip_files)*15}s)")
    else:
        print("No clips generated.")


if __name__ == "__main__":
    main()
