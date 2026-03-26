import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

class Config:
    # ── Ollama (Local LLM) ──
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")

    # ── Paths ──
    OUTPUT_DIR = str(BASE_DIR / "outputs")
    TEMP_DIR = str(BASE_DIR / "temp")
    ASSETS_DIR = str(BASE_DIR / "assets")
    FONT_DIR = str(BASE_DIR / "assets" / "fonts")

    # ── Video Settings (9:16 portrait for Reels) ──
    VIDEO_WIDTH = 1080
    VIDEO_HEIGHT = 1920
    FPS = 24

    # ── Character Settings ──
    CHARACTER_SIZE = 500          # px, character image dimension
    CHARACTER_RENDER_SIZE = 600   # on the video canvas

    # ── TTS Voice Map ──
    VOICES = {
        "hindi": {
            "male_1":   "hi-IN-MadhurNeural",
            "male_2":   "hi-IN-MadhurNeural",
            "female_1": "hi-IN-SwaraNeural",
            "female_2": "hi-IN-SwaraNeural",
            "narrator": "hi-IN-MadhurNeural",
        },
        "english": {
            "male_1":   "en-US-GuyNeural",
            "male_2":   "en-US-ChristopherNeural",
            "female_1": "en-US-JennyNeural",
            "female_2": "en-US-AriaNeural",
            "narrator": "en-US-GuyNeural",
        },
    }

    # ── Colour Palette for backgrounds ──
    BG_GRADIENTS = {
        "dramatic": [("#1a0a2e", "#16213e", "#0f3460")],
        "funny":    [("#ff9a9e", "#fecfef", "#fdfbfb")],
        "romantic":  [("#ee9ca7", "#ffdde1", "#f8b4c8")],
        "sad":      [("#2c3e50", "#3498db", "#2c3e50")],
        "angry":    [("#cb2d3e", "#ef473a", "#cb2d3e")],
        "default":  [("#0f0c29", "#302b63", "#24243e")],
    }

    # ── Food-item presets (shape + colour) ──
    FOOD_PRESETS = {
        "rasgulla":    {"shape": "circle",    "color": "#FAFAFA", "outline": "#E0D5C0", "accent": "#F5E6CA"},
        "gulab jamun": {"shape": "oval",      "color": "#8B4513", "outline": "#5C2E00", "accent": "#A0522D"},
        "jalebi":      {"shape": "circle",    "color": "#FF8C00", "outline": "#CC7000", "accent": "#FFD700"},
        "samosa":      {"shape": "triangle",  "color": "#DAA520", "outline": "#B8860B", "accent": "#F4C430"},
        "chilli":      {"shape": "chilli",    "color": "#CC0000", "outline": "#8B0000", "accent": "#FF4444"},
        "green chilli":{"shape": "chilli",    "color": "#228B22", "outline": "#006400", "accent": "#32CD32"},
        "paneer":      {"shape": "rectangle", "color": "#FFFDD0", "outline": "#E8E4C9", "accent": "#FFF8DC"},
        "idli":        {"shape": "circle",    "color": "#F5F5F5", "outline": "#DCDCDC", "accent": "#FFFFFF"},
        "dosa":        {"shape": "oval",      "color": "#F0C080", "outline": "#D4A060", "accent": "#FFD700"},
        "biryani":     {"shape": "circle",    "color": "#FFD700", "outline": "#DAA520", "accent": "#FFA500"},
        "chai":        {"shape": "circle",    "color": "#D2691E", "outline": "#8B4513", "accent": "#CD853F"},
        "ladoo":       {"shape": "circle",    "color": "#FFD700", "outline": "#DAA520", "accent": "#FFA500"},
        "pav bhaji":   {"shape": "circle",    "color": "#FF6347", "outline": "#CC4030", "accent": "#FF7F50"},
        "vada pav":    {"shape": "circle",    "color": "#DAA520", "outline": "#B8860B", "accent": "#FFD700"},
        "pani puri":   {"shape": "circle",    "color": "#F4A460", "outline": "#D2691E", "accent": "#DEB887"},
        "default":     {"shape": "circle",    "color": "#87CEEB", "outline": "#4682B4", "accent": "#B0E0E6"},
    }

# Create dirs on import
for d in [Config.OUTPUT_DIR, Config.TEMP_DIR, Config.ASSETS_DIR, Config.FONT_DIR]:
    os.makedirs(d, exist_ok=True)