# backend/app/model.py
print("🚨 LOADING model.py FROM:", __file__)

from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=env_path)


import os
import requests
import json
from typing import List, Union

# Config - prefer GROQ if available, otherwise Ollama/OpenAI/demo

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


# Groq OpenAI-compatible URL
GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"

def _call_groq_chat(
    messages: List[dict],
    api_key: str,
    max_tokens: int = 256,
    temperature: float = 0.2,
) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    }

    resp = requests.post(
        GROQ_CHAT_URL,
        headers=headers,
        json=payload,
        timeout=60,
    )

    if resp.status_code != 200:
        print("🔴 GROQ STATUS:", resp.status_code)
        print("🔴 GROQ BODY:", resp.text)
        resp.raise_for_status()

    data = resp.json()
    return data["choices"][0]["message"]["content"]

    # OpenAI-compatible shape: choices[0].message.content
    if "choices" in data and len(data["choices"]) > 0:
        choice = data["choices"][0]
        if "message" in choice and isinstance(choice["message"], dict):
            return choice["message"].get("content", "")
        return choice.get("text", "") or ""
    return data.get("text", "") or json.dumps(data)

def _call_ollama(prompt: str, max_tokens: int = 512):
    try:
        r = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": os.getenv("OLLAMA_MODEL", "llama3"), "prompt": prompt, "max_tokens": max_tokens},
            timeout=60,
        )
        r.raise_for_status()
        d = r.json()
        return d.get("response") or d.get("text") or json.dumps(d)
    except Exception as e:
        return f"[OLLAMA_ERROR] {e}"

def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Use OpenAI embeddings if OPENAI_API_KEY is set, else deterministic pseudo-embeddings for dev.
    """
    

def generate(prompt: str, max_tokens: int = 512, temperature: float = 0.2) -> Union[str, dict]:
    import os

    # ✅ Read env vars at RUNTIME (correct approach)
    groq_key = os.getenv("GROQ_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    use_ollama = os.getenv("OLLAMA_ENABLED", "0") == "1"

    USE_GROQ = groq_key is not None and len(groq_key.strip()) > 10
    USE_OPENAI = openai_key is not None and len(openai_key.strip()) > 10
    USE_OLLAMA = use_ollama

    print("DEBUG → generate() called")
    print("DEBUG → USE_GROQ:", USE_GROQ)
    print("DEBUG → USE_OLLAMA:", USE_OLLAMA)
    print("DEBUG → USE_OPENAI:", USE_OPENAI)

    system_msg = {
    "role": "system",
    "content": (
        "You are an audit intelligence assistant. "
        "Return a JSON object with keys: summary, risk_flags, confidence."
    )
}


    user_msg = {"role": "user", "content": prompt}
    messages = [system_msg, user_msg]

    # 1️⃣ GROQ
    if USE_GROQ:
        print("DEBUG → ENTERING GROQ BLOCK")
        try:
            raw = _call_groq_chat(
    messages,
    api_key=groq_key,
    max_tokens=max_tokens,
    temperature=temperature,
)

            try:
                parsed = json.loads(raw)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                return raw
        except Exception as e:
            print("[GROQ_ERROR]", e)

    # 2️⃣ OLLAMA
    if USE_OLLAMA:
        print("DEBUG → ENTERING OLLAMA BLOCK")
        try:
            raw = _call_ollama(prompt, max_tokens=max_tokens)
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                return raw
        except Exception as e:
            print("[OLLAMA_ERROR]", e)

    # 3️⃣ OPENAI
    if USE_OPENAI:
        print("DEBUG → ENTERING OPENAI BLOCK")
        try:
            import openai
            openai.api_key = openai_key
            resp = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[system_msg, user_msg],
                max_tokens=max_tokens,
                temperature=temperature,
            )
            text = resp["choices"][0]["message"]["content"]
            try:
                parsed = json.loads(text)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                return text
        except Exception as e:
            print("[OPENAI_ERROR]", e)

    # 4️⃣ FINAL DEMO FALLBACK
    return "[DEMO SUMMARY] No LLM provider configured."

