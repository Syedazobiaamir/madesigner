"""
Task 2.2 — AI Image Description & Auto-Tagging System
Uses Claude Vision to batch-process advertising images and output structured JSON.
"""

import os
import json
import base64
import sys
from pathlib import Path

import anthropic

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

MEDIA_TYPE_MAP = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".webp": "image/webp",
}

SYSTEM_PROMPT = """You are an expert advertising analyst and brand safety reviewer.
Analyze advertising images and return structured JSON insights with precision.

Always respond with ONLY valid JSON — no markdown fences, no preamble, no explanation."""

USER_PROMPT = """Analyze this advertising image and return ONLY valid JSON matching this exact schema:
{
  "alt_text": "Detailed accessibility-focused description of the image (1-2 sentences)",
  "tags": ["tag1", "tag2", "tag3"],
  "brand_safety_score": 8,
  "use_cases": ["use case 1", "use case 2", "use case 3"]
}

Rules:
- alt_text: describe what is visually present — people, objects, colors, text, setting
- tags: 6-10 descriptive content/visual tags (e.g. "outdoor", "fitness", "young-adult", "product-shot")
- brand_safety_score: integer 1-10 (10 = perfectly safe for all brands, 1 = unsafe/controversial)
- use_cases: 3-5 specific advertising campaign contexts this image suits

Return ONLY valid JSON. No markdown. No extra text."""

# ─────────────────────────────────────────────
# Core Functions
# ─────────────────────────────────────────────
def encode_image(image_path: Path) -> str:
    """Base64-encode an image file."""
    with open(image_path, "rb") as f:
        return base64.standard_b64encode(f.read()).decode("utf-8")


def analyze_image(client: anthropic.Anthropic, image_path: Path) -> dict:
    """Send image to Claude Vision and return parsed analysis."""
    ext = image_path.suffix.lower()
    media_type = MEDIA_TYPE_MAP[ext]
    image_data = encode_image(image_path)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {"type": "text", "text": USER_PROMPT},
                ],
            }
        ],
    )

    raw = response.content[0].text.strip()
    cleaned = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(cleaned)


# ─────────────────────────────────────────────
# Batch Processor
# ─────────────────────────────────────────────
def process_folder(folder_path: str, output_file: str = "tags_output.json") -> list:
    """Batch process all images in a folder and write tags_output.json."""
    client = anthropic.Anthropic()
    folder = Path(folder_path)

    if not folder.exists():
        raise FileNotFoundError(f"Folder not found: {folder_path}")

    image_files = sorted(f for f in folder.iterdir() if f.is_file())

    if not image_files:
        print(f"No files found in {folder_path}")
        return []

    print(f"Found {len(image_files)} file(s) in '{folder_path}'\n")

    results = []

    for image_file in image_files:
        ext = image_file.suffix.lower()
        entry = {"filename": image_file.name}

        # Handle unsupported formats
        if ext not in SUPPORTED_FORMATS:
            entry["error"] = f"Unsupported format '{ext}'. Supported: {', '.join(SUPPORTED_FORMATS)}"
            print(f"  [SKIP]  {image_file.name} — unsupported format")
            results.append(entry)
            continue

        # Analyze with Claude Vision
        try:
            print(f"  [Processing]  {image_file.name} ...", end=" ", flush=True)
            analysis = analyze_image(client, image_file)
            entry.update(analysis)
            score = analysis.get("brand_safety_score", "?")
            print(f"done  (safety: {score}/10)")

        except json.JSONDecodeError as e:
            entry["error"] = f"Failed to parse AI response as JSON: {e}"
            print(f"ERROR — JSON parse failed")

        except Exception as e:
            entry["error"] = str(e)
            print(f"ERROR — {e}")

        results.append(entry)

    # Write output
    output_path = Path(output_file)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nDone! Saved {len(results)} result(s) to '{output_path}'")
    return results


# ─────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "test_images"
    output = sys.argv[2] if len(sys.argv) > 2 else "tags_output.json"

    print(f"=== AI Image Tagger ===")
    print(f"Folder : {folder}")
    print(f"Output : {output}\n")

    try:
        process_folder(folder, output)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
