import os
import requests
import base64

API_KEY = os.environ.get("DASHSCOPE_API_KEY", "")
IMG_URL = "https://dashscope-intl.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

# FRAME 1 — Innocent origin shot
START_PROMPT = (
    "A small friendly AI mascot called OpenClaw, soft rounded design, glowing blue eyes, "
    "standing in a clean futuristic lab, holographic screens floating gently around it, "
    "warm lighting, pastel colors, playful and curious expression, "
    "cinematic depth of field, high detail, 3D animated style, Pixar-like but original, "
    "cozy tech vibe, slow camera zoom in, feeling of innocence and discovery, "
    "16:9 widescreen cinematic composition"
)

# FRAME 2 — Same mascot evolved into powerful AI guardian (reference image passed in)
END_PROMPT = (
    "The exact same OpenClaw mascot character from the reference image, "
    "transformed into a powerful high-tech AI guardian, sharper glowing edges, "
    "neon energy veins across its body, confident stance, "
    "futuristic city of connected platforms behind it, data streams flowing like lightning, "
    "dramatic lighting, dark cinematic cyberpunk atmosphere, ultra-detailed, "
    "epic hero shot, wide angle lens, intense glowing eyes, "
    "feeling of unstoppable intelligence and control, "
    "16:9 widescreen cinematic composition, same character as reference"
)


def generate_image_text_only(label, prompt, size="1280*720"):
    """Step 1: generate start frame with text only."""
    payload = {
        "model": "wan2.6-t2i",
        "input": {
            "messages": [{"role": "user", "content": [{"text": prompt}]}]
        },
        "parameters": {
            "prompt_extend": True,
            "watermark": False,
            "n": 1,
            "size": size
        }
    }
    print(f"\n[{label}] Generating (text-only)...")
    r = requests.post(IMG_URL, headers=HEADERS, json=payload, timeout=120)
    if r.status_code == 200:
        data = r.json()
        choices = data.get("output", {}).get("choices", [])
        if choices:
            for item in choices[0].get("message", {}).get("content", []):
                if isinstance(item, dict) and "image" in item:
                    url = item["image"]
                    filename = f"{label}.png"
                    img_r = requests.get(url, timeout=60)
                    if img_r.status_code == 200:
                        with open(filename, "wb") as f:
                            f.write(img_r.content)
                        print(f"  Saved : {filename}")
                        print(f"  URL   : {url}")
                    return url, filename
    else:
        print(f"  Error {r.status_code}: {r.text}")
    return None, None


def generate_image_with_reference(label, prompt, ref_image_url, size="1280*720"):
    """Step 2: generate end frame using start frame as reference for mascot consistency."""
    payload = {
        "model": "wan2.6-image",  # editing/reference model supports image input
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"text": prompt},
                        {"image": ref_image_url}   # reference mascot image
                    ]
                }
            ]
        },
        "parameters": {
            "prompt_extend": True,
            "watermark": False,
            "n": 1,
            "enable_interleave": False,
            "size": size
        }
    }
    print(f"\n[{label}] Generating (with mascot reference)...")
    r = requests.post(IMG_URL, headers=HEADERS, json=payload, timeout=120)
    if r.status_code == 200:
        data = r.json()
        choices = data.get("output", {}).get("choices", [])
        if choices:
            for item in choices[0].get("message", {}).get("content", []):
                if isinstance(item, dict) and "image" in item:
                    url = item["image"]
                    filename = f"{label}.png"
                    img_r = requests.get(url, timeout=60)
                    if img_r.status_code == 200:
                        with open(filename, "wb") as f:
                            f.write(img_r.content)
                        print(f"  Saved : {filename}")
                        print(f"  URL   : {url}")
                    return url, filename
    else:
        print(f"  Error {r.status_code}: {r.text}")
    return None, None


if __name__ == "__main__":
    print("=" * 55)
    print("Step 1/2 — Generate mascot start frame")
    print("=" * 55)
    start_url, start_file = generate_image_text_only("frame_start_mascot", START_PROMPT)

    if start_url:
        print("\n" + "=" * 55)
        print("Step 2/2 — Generate UI end frame using mascot as reference")
        print("=" * 55)
        end_url, end_file = generate_image_with_reference(
            "frame_end_ui", END_PROMPT, ref_image_url=start_url
        )
    else:
        print("\nStart frame failed — cannot generate end frame without reference.")

    print("\n" + "=" * 55)
    print("Done — review both frames before running video generation")
    print("  frame_start_mascot.png  →  mascot reveal")
    print("  frame_end_ui.png        →  UI end card (same mascot)")
    print("=" * 55)
