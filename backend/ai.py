"""Itinerary generation with Google Gemini (REST API, free tier)."""
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# Any Gemini text model works; flash models are fast and on the free tier
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
# Tried next when the first model is retired (404) or busy (429/5xx). The "latest" alias
# always points to Google's current Flash-Lite model.
FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-flash-lite-latest")
RETRY_STATUSES = {404, 429, 500, 503}
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class ItineraryError(Exception):
    """Raised when the itinerary could not be generated."""


def build_prompt(description: str, destinations: list[str]) -> str:
    route = " → ".join(destinations)
    return (
        "You are a travel planner. Write a day-by-day itinerary for this trip.\n\n"
        f"Route, in this order: {route}\n"
        f"What the traveller wants: {description}\n\n"
        "Rules:\n"
        "- Visit the destinations in the given order and say when to travel between them and how.\n"
        "- Use one heading per day, like 'Day 1: Copenhagen', with morning, afternoon and evening.\n"
        "- Match the length, budget and interests in the description. If no length is given, pick a sensible one.\n"
        "- Name real sights, areas and kinds of food, and keep it practical.\n"
        "- End with a short list of tips (transport tickets, booking ahead, what to pack).\n"
        "Use Markdown and keep it under 700 words."
    )


def generate_itinerary(description: str, destinations: list[str]) -> str:
    if not GEMINI_API_KEY:
        raise ItineraryError("GEMINI_API_KEY is not set in backend/.env")

    models = [GEMINI_MODEL] + ([FALLBACK_MODEL] if FALLBACK_MODEL and FALLBACK_MODEL != GEMINI_MODEL else [])
    prompt = {"contents": [{"parts": [{"text": build_prompt(description, destinations)}]}]}
    for model in models:
        try:
            response = httpx.post(
                GEMINI_URL.format(model=model),
                headers={"x-goog-api-key": GEMINI_API_KEY},
                json=prompt,
                timeout=60,
            )
        except httpx.HTTPError as e:
            raise ItineraryError(f"Could not reach Gemini: {e}") from e
        if response.status_code not in RETRY_STATUSES:
            break

    if response.status_code != 200:
        raise ItineraryError(f"Gemini returned {response.status_code}: {response.text[:200]}")

    try:
        parts = response.json()["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts).strip()
    except (KeyError, IndexError, ValueError) as e:
        raise ItineraryError("Gemini returned an unexpected response") from e

    if not text:
        raise ItineraryError("Gemini returned an empty itinerary")
    return text
