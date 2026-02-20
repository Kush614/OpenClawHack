import os
import requests
import json
import time

# Singapore region API
API_KEY = os.environ.get("DASHSCOPE_API_KEY", "")
BASE_URL = "https://dashscope-intl.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

# 12 professional prompts: OpenClaw mascot (a friendly crab/lobster claw character)
# interacting with popular messaging/social apps
PROMPTS = [
    # Gmail
    "A cute anthropomorphic claw mascot character named OpenClaw, with big expressive eyes and a friendly smile, sitting at a modern desk excitedly reading emails on a glowing laptop screen showing the Gmail interface with the red Gmail logo, professional digital art style, vibrant colors, clean white background, 3D cartoon render",

    "OpenClaw mascot character, a cheerful anthropomorphic claw with googly eyes, wearing a tiny red Gmail envelope as a hat, holding a stack of colorful email envelopes, celebrating with confetti, professional mascot illustration, bright and clean background, high quality digital art",

    # WhatsApp
    "OpenClaw mascot, a friendly cartoon claw character with expressive eyes, holding a giant green WhatsApp chat bubble showing a thumbs up emoji, surrounded by floating message bubbles and green sparkles, professional mascot art, clean background, vibrant 3D cartoon style",

    "OpenClaw mascot character joyfully typing on a phone showing the WhatsApp interface with green chat bubbles, the claw character has a big smile and is surrounded by emoji reactions, professional digital illustration, clean modern background, bright colors",

    # Discord
    "OpenClaw mascot, a cute anthropomorphic claw character, wearing a tiny Discord Blurple headset, sitting inside a Discord server interface with colorful channel names visible, waving at the camera with a big grin, professional mascot digital art, dark Discord-themed background with purple accents",

    "OpenClaw mascot character gaming and chatting on Discord, surrounded by the Discord logo and floating emoji reactions like hearts and stars, the claw character looks excited and happy, professional 3D cartoon render, clean vibrant background",

    # Telegram
    "OpenClaw mascot, a friendly cartoon claw character with big eyes, riding on a giant Telegram paper plane through a bright blue sky with clouds, holding a Telegram logo flag, professional mascot illustration, clean sky blue background, high quality digital art",

    "OpenClaw mascot character sending a Telegram message, the claw character is surrounded by blue Telegram chat bubbles and the Telegram logo, looking happy and connected, professional digital art style, clean modern background",

    # Multi-app group scenes
    "OpenClaw mascot character standing confidently in the center, surrounded by the logos of Gmail, WhatsApp, Discord, and Telegram arranged in a circle around it, the claw character is smiling and giving a thumbs up, professional mascot poster art, clean white background, vibrant colors, high quality digital illustration",

    "OpenClaw mascot at a fun party scene with Gmail, WhatsApp, Discord, and Telegram app icons as friendly cartoon characters dancing together, colorful confetti and streamers, professional digital art, festive vibrant background",

    "OpenClaw mascot character holding four phones simultaneously, each screen showing Gmail, WhatsApp, Discord, and Telegram respectively, looking overwhelmed but happy and smiling, professional cartoon illustration, clean background, bright colors",

    "OpenClaw mascot in a superhero cape with the logos of Gmail, WhatsApp, Discord, and Telegram on its chest, striking a heroic pose, professional mascot art, dynamic background with light rays, vibrant colors, high quality 3D cartoon render"
]

def generate_image(prompt, index):
    payload = {
        "model": "wan2.6-t2i",
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"text": prompt}
                    ]
                }
            ]
        },
        "parameters": {
            "prompt_extend": True,
            "watermark": False,
            "n": 1,
            "size": "1280*1280"
        }
    }

    print(f"\n[{index+1}/12] Generating image...")
    print(f"Prompt: {prompt[:80]}...")

    response = requests.post(BASE_URL, headers=HEADERS, json=payload, timeout=120)

    if response.status_code == 200:
        data = response.json()
        # Extract image URL from response
        try:
            output = data.get("output", {})
            choices = output.get("choices", [])
            if choices:
                content = choices[0].get("message", {}).get("content", [])
                for item in content:
                    if isinstance(item, dict) and "image" in item:
                        img_url = item["image"]
                        print(f"  Image URL: {img_url}")
                        download_image(img_url, index)
                        return img_url
            print(f"  Raw response: {json.dumps(data, indent=2)}")
        except Exception as e:
            print(f"  Parse error: {e}")
            print(f"  Raw response: {json.dumps(data, indent=2)}")
    else:
        print(f"  Error {response.status_code}: {response.text}")

    return None

def download_image(url, index):
    """Download and save image locally."""
    try:
        img_response = requests.get(url, timeout=60)
        if img_response.status_code == 200:
            filename = f"openclaw_image_{index+1:02d}.png"
            with open(filename, "wb") as f:
                f.write(img_response.content)
            print(f"  Saved: {filename}")
        else:
            print(f"  Download failed: {img_response.status_code}")
    except Exception as e:
        print(f"  Download error: {e}")

def main():
    print("=" * 60)
    print("OpenClaw Mascot Image Generator")
    print("Using WAN 2.6 Image Model via Alibaba DashScope")
    print("=" * 60)

    results = []
    for i, prompt in enumerate(PROMPTS):
        url = generate_image(prompt, i)
        results.append({"index": i+1, "url": url, "prompt": prompt})
        # Small delay between requests to be polite to the API
        if i < len(PROMPTS) - 1:
            time.sleep(2)

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    successful = [r for r in results if r["url"]]
    print(f"Generated: {len(successful)}/{len(PROMPTS)} images")
    for r in successful:
        print(f"  [{r['index']:02d}] {r['url']}")

if __name__ == "__main__":
    main()
