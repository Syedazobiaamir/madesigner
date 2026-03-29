import os
import requests
import time
import json
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env file

# ------------------------------
# CONFIG
# ------------------------------
API_KEY = os.environ.get("ANTHROPIC_API_KEY")
if not API_KEY:
    raise EnvironmentError("ANTHROPIC_API_KEY environment variable is not set.")
MODEL = "claude-sonnet-4-6"             # valid model string
MAX_TOKENS = 600
TEMPERATURE = 0.7
RETRIES = 3
SLEEP_BETWEEN_RETRIES = 2

# ------------------------------
# FUNCTION TO CALL ANTHROPIC API
# ------------------------------
def call_anthropic_api(prompt):
    url = "https://api.anthropic.com/v1/messages"   # correct endpoint
    headers = {
        "x-api-key": API_KEY,
        "anthropic-version": "2023-06-01",           # required header
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,                    # correct key name
        "temperature": TEMPERATURE,
        "messages": [                                # messages array format
            {"role": "user", "content": prompt}
        ]
    }
    for attempt in range(RETRIES):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data["content"][0]["text"].strip()   # correct response parsing
        except requests.exceptions.RequestException as e:
            print(f"Attempt {attempt+1} failed: {e}")
            if hasattr(e, "response") and e.response is not None:
                print("Response body:", e.response.text)
            time.sleep(SLEEP_BETWEEN_RETRIES)
    return None

# ------------------------------
# MAIN SCRIPT
# ------------------------------
if __name__ == "__main__":
    product_brief = (
        "New luxury perfume for men, brand name: Noir, "
        "target: 30-45 year old professionals."
    )

    # ------------------------------
    # Advanced Prompt Engineering
    # ------------------------------
    prompt = f"""
You are a professional advertising copywriter. Generate 3 distinct ad copy variations in JSON.
Each variation must include the keys: headline, tagline, body, cta.
Use a professional, sophisticated, and appealing tone suitable for luxury products.
Example variation format:
{{
    "headline": "Luxury in Every Drop",
    "tagline": "Noir - Timeless Elegance",
    "body": "Experience the sophisticated aroma of Noir, crafted for professionals...",
    "cta": "Shop Now"
}}
Now generate 3 variations for this product: {product_brief}
Return output as a single JSON object with keys:
"variation_1", "variation_2", "variation_3"
Each variation must be complete, distinct, and ready for use in marketing campaigns.
Return ONLY valid JSON with no markdown fences or extra text.
"""

    # Call Anthropic API
    completion = call_anthropic_api(prompt)

    # ------------------------------
    # Parse JSON safely
    # ------------------------------
    if completion is None:
        print("API request failed after all retries.")
    else:
        try:
            # Strip markdown fences if model adds them anyway
            clean = completion.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            variations = json.loads(clean)
        except json.JSONDecodeError:
            variations = {
                f"variation_{i}": {
                    "headline": completion,
                    "tagline": completion,
                    "body": completion,
                    "cta": completion
                }
                for i in range(1, 4)
            }

        print(json.dumps(variations, indent=4))

