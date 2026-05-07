import requests, os, time
from dotenv import load_dotenv
load_dotenv()

MODELS = [
    # Large and powerful - use first
    "openai/gpt-oss-120b:free",
    "nousresearch/hermes-3-llama-3.1-405b:free",
    "nvidia/nemotron-3-super-120b-a12b:free",
    "meta-llama/llama-3.3-70b-instruct:free",
    "qwen/qwen3-next-80b-a3b-instruct:free",
    "inclusionai/ling-2.6-1t:free",
    "minimax/minimax-m2.5:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "cognitivecomputations/dolphin-mistral-24b-venice-edition:free",
    "poolside/laguna-m.1:free",
    "tencent/hy3-preview:free",
    "z-ai/glm-4.5-air:free",
    "qwen/qwen3-coder:free",
    # Medium - solid fallbacks
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "nvidia/nemotron-3-nano-30b-a3b:free",
    "nvidia/nemotron-nano-12b-v2-vl:free",
    "nvidia/nemotron-nano-9b-v2:free",
    "openai/gpt-oss-20b:free",
    "poolside/laguna-xs.2:free",
    "liquid/lfm-2.5-1.2b-thinking:free",
    "liquid/lfm-2.5-1.2b-instruct:free",
    # Last resort
    "meta-llama/llama-3.2-3b-instruct:free",
    "baidu/cobuddy:free",
    "baidu/qianfan-ocr-fast:free",
    "openrouter/owl-alpha",
    "openrouter/free",
]

API_KEY = os.getenv("OPENROUTER_API_KEY")
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://atlas.auricedge.site",
    "X-Title": "Atlas"
}

def call_model(messages, system_prompt="", max_tokens=1000):
    full = []
    if system_prompt:
        full.append({"role": "system", "content": system_prompt})
    full.extend(messages)
    for model in MODELS:
        short = model.split("/")[-1]
        try:
            r = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=HEADERS,
                json={"model": model, "messages": full, "max_tokens": max_tokens},
                timeout=60
            )
            if r.status_code == 200:
                print(f"  [{short}]")
                return r.json()["choices"][0]["message"]["content"]
            elif r.status_code == 429:
                print(f"  [{short} busy, trying next...]")
            else:
                print(f"  [{short} error {r.status_code}]")
        except Exception as e:
            print(f"  [{short} failed: {e}]")
    return "All models busy. Try again in 30 seconds."
