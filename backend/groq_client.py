"""
Multi-provider AI client helpers for async AI chat usage.
Supports Groq, Google Gemini, OpenRouter, and OpenAI-compatible free APIs
with automatic fallback and graceful offline responses if no key is configured.
"""

import asyncio
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = (
    "You are a crisp, professional fitness and nutrition coach. "
    "Give direct, practical, evidence-based advice in 3-4 concise bullet points. "
    "No fluff or long paragraphs. Focus on consistency, proper form, and actionable steps. "
    "Safety: Never diagnose medical conditions or prescribe extreme calorie deficits; "
    "for sharp pain, injuries, or medical issues, advise consulting a qualified doctor or physiotherapist."
)


def _format_response_text(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines[:5])


def _call_groq(prompt: str, api_key: str) -> str:
    from groq import Groq

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.4,
        max_tokens=220,
        top_p=1,
        stream=False,
    )
    return _format_response_text(response.choices[0].message.content or "")


def _call_gemini(prompt: str, api_key: str) -> str:
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"{SYSTEM_PROMPT}\n\nUser: {prompt}"}
                ]
            }
        ],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 220},
    }
    with httpx.Client(timeout=20.0) as client:
        resp = client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return _format_response_text(text)


def _call_openrouter(prompt: str, api_key: str) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free"),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.4,
        "max_tokens": 220,
    }
    with httpx.Client(timeout=20.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        text = data["choices"][0]["message"]["content"]
        return _format_response_text(text)


def _offline_fallback(prompt: str) -> str:
    # Extract the actual user message if wrapped in RAG/context prompt
    user_part = prompt
    for marker in ("User message:", "User:", "Question:"):
        if marker in prompt:
            user_part = prompt.split(marker)[-1]
            break
    else:
        lines = [l.strip() for l in prompt.splitlines() if l.strip()]
        if lines:
            user_part = lines[-1]
    lower = user_part.strip().lower()

    if lower in {"hi", "hello", "hey", "hii", "yo"} or len(lower) <= 4:
        return (
            "- Hey! Ready to train today.\n"
            "- Ask me for today's workout, meal ideas, or recovery tips.\n"
            "- (Tip: Add a free GROQ_API_KEY, GEMINI_API_KEY, or OPENROUTER_API_KEY in backend/.env for live AI coaching.)"
        )
    if any(w in lower for w in ["workout", "exercise", "gym", "push", "pull", "legs", "training"]):
        return (
            "- Warm up 5-8 mins, then hit 3-4 compound exercises (squats, push-ups, rows, overhead press).\n"
            "- Aim for 3 sets of 8-12 controlled reps with 60-90s rest between sets.\n"
            "- Track your weights/reps in Workout Logger to beat your numbers next week."
        )
    if any(w in lower for w in ["eat", "diet", "food", "meal", "protein", "breakfast", "lunch", "dinner"]):
        return (
            "- Breakfast: Oats or 3-4 egg whites + 1 whole egg (or paneer bhurji) with fruit.\n"
            "- Lunch/Dinner: Dal/chicken/tofu + 1-2 rotis or brown rice + green sabzi & salad.\n"
            "- Snack: Roasted chana, Greek yogurt, or a handful of almonds."
        )
    if any(w in lower for w in ["tired", "sore", "fatigue", "rest", "pain", "recovery", "sleep"]):
        return (
            "- Take an active recovery day: 20-30 min brisk walk + light stretching.\n"
            "- Prioritize 7.5-8 hours of sleep and 3-4L water today.\n"
            "- Keep protein high so your muscles repair faster."
        )
    return (
        "- Warm up 5-8 mins, then hit 3-4 compound exercises (squats, push-ups, rows, overhead press).\n"
        "- Aim for 3 sets of 8-12 controlled reps with 60-90s rest between sets.\n"
        "- Track your weights/reps in Workout Logger to beat your numbers next week."
    )


def _sync_chat_completion(prompt: str) -> str:
    providers = []
    if os.getenv("GROQ_API_KEY"):
        providers.append(("Groq", lambda: _call_groq(prompt, os.getenv("GROQ_API_KEY"))))
    if os.getenv("GEMINI_API_KEY"):
        providers.append(("Gemini", lambda: _call_gemini(prompt, os.getenv("GEMINI_API_KEY"))))
    if os.getenv("OPENROUTER_API_KEY"):
        providers.append(("OpenRouter", lambda: _call_openrouter(prompt, os.getenv("OPENROUTER_API_KEY"))))

    last_error = None
    for name, fn in providers:
        try:
            result = fn()
            if result:
                return result
        except Exception as exc:
            last_error = f"{name}: {exc}"
            print(f"[AI_PROVIDER_ERROR] {last_error}")
            continue

    if not providers:
        return _offline_fallback(prompt)

    return _offline_fallback(prompt)


async def get_ai_response(prompt: str) -> str:
    return await asyncio.to_thread(_sync_chat_completion, prompt)
