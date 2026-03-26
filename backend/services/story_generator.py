"""
Generates a structured script using Ollama (local LLM).
"""
import json
import re
import aiohttp
from config import Config


class StoryGenerator:

    def __init__(self):
        self.cfg = Config()

    # ────────────────────────────────────────────
    async def generate(self, concept: str, duration: str = "short",
                       language: str = "hindi", style: str = "dramatic") -> dict:
        """Return a structured script dict."""
        dur_guide = {
            "short":  "4-6 short dialogues, ~30 seconds video",
            "medium": "8-10 short dialogues, ~60 seconds video",
            "long":   "12-16 short dialogues, ~90 seconds video",
        }

        prompt = self._build_prompt(concept, dur_guide.get(duration, dur_guide["short"]),
                                     language, style)
        raw = await self._call_ollama(prompt)
        script = self._parse(raw)
        return script

    # ────────────────────────────────────────────
    def _build_prompt(self, concept, duration_guide, language, style):
        return f"""You are a viral Instagram Reels script writer specialising in funny 
anthropomorphic food-item stories (like trending "Rasgulla ki shaadi" reels).

CONCEPT: {concept}
TARGET: {duration_guide}
DIALOGUE LANGUAGE: {language}
MOOD/STYLE: {style}

Return ONLY valid JSON (no markdown, no explanation) with this exact schema:

{{
  "title": "catchy reel title",
  "background_mood": "dramatic",
  "characters": [
    {{
      "id": "char_1",
      "name": "Rasgulla",
      "description": "A soft white rasgulla, sweet and innocent personality",
      "voice": "male_1",
      "color_hint": "white"
    }},
    {{
      "id": "char_2",
      "name": "Green Chilli",
      "description": "A spicy green chilli, hot-tempered and sassy",
      "voice": "female_1",
      "color_hint": "green"
    }}
  ],
  "scenes": [
    {{
      "scene_id": 1,
      "character_id": "char_1",
      "dialogue": "actual dialogue text in {language}",
      "emotion": "happy",
      "direction": "character bounces in excitement",
      "emoji": "😊"
    }}
  ]
}}

RULES:
1. Dialogues must be in {language}. Keep each dialogue under 15 words.
2. Make it HILARIOUS and DRAMATIC — exaggerated emotions, plot twists.
3. Emotions: happy, angry, sad, shocked, shy, dramatic, evil, crying, love
4. Every character must have a unique id starting with "char_"
5. First scene must be a hook (dramatic / funny opening).
6. Last scene must be a punchline or twist.
7. voice must be one of: male_1, male_2, female_1, female_2, narrator
8. Return raw JSON only. No ```json blocks, no extra text."""

    # ────────────────────────────────────────────
    async def _call_ollama(self, prompt: str) -> str:
        payload = {
            "model": self.cfg.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.9, "num_predict": 2048},
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.cfg.OLLAMA_URL}/api/generate",
                                    json=payload, timeout=aiohttp.ClientTimeout(total=120)) as resp:
                data = await resp.json()
                return data.get("response", "")

    # ────────────────────────────────────────────
    def _parse(self, raw: str) -> dict:
        # Try direct parse
        raw = raw.strip()
        # Remove markdown fences if present
        raw = re.sub(r"^```(?:json)?", "", raw)
        raw = re.sub(r"```$", "", raw.strip())

        try:
            script = json.loads(raw)
        except json.JSONDecodeError:
            # Try to extract JSON object
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                script = json.loads(match.group())
            else:
                raise ValueError(f"LLM did not return valid JSON:\n{raw[:500]}")

        # ── Validate & fix ──
        script.setdefault("title", "Untitled Reel")
        script.setdefault("background_mood", "default")
        script.setdefault("characters", [])
        script.setdefault("scenes", [])

        char_ids = {c["id"] for c in script["characters"]}

        for i, scene in enumerate(script["scenes"]):
            scene.setdefault("scene_id", i + 1)
            scene.setdefault("emotion", "neutral")
            scene.setdefault("emoji", "")
            scene.setdefault("direction", "")
            if scene.get("character_id") not in char_ids and char_ids:
                scene["character_id"] = list(char_ids)[0]

        return script