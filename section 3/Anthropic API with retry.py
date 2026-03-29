import requests
import time

def call_anthropic_api(prompt, api_key, retries=3):
    url = "https://api.anthropic.com/v1/complete"
    
    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json"
    }

    payload = {
        "model": "claude-2",
        "prompt": f"Human: {prompt}\n\nAssistant:",
        "max_tokens_to_sample": 100
    }

    for attempt in range(retries):
        try:
            response = requests.post(url, headers=headers, json=payload)

            if response.status_code == 200:
                return response.json()["completion"]

            elif response.status_code == 429:  # Rate limit
                print(f"Rate limit hit. Retrying {attempt+1}...")
                time.sleep(2)

            else:
                print("Error:", response.text)
                break

        except Exception as e:
            print("Exception:", e)

    return "Failed after retries"