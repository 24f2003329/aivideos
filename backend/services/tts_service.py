"""
Text-to-Speech using edge-tts (free, unlimited, great quality).
Supports Hindi, English, and many other languages.
"""
import edge_tts
import os
import uuid
from config import Config


class TTSService:

    def __init__(self):
        self.cfg = Config()

    async def synthesize(self, text: str, voice_key: str,
                         language: str = "hindi",
                         emotion: str = "neutral") -> str:
        """
        Generate speech audio file. Returns path to .mp3 file.
        """
        voices = self.cfg.VOICES.get(language, self.cfg.VOICES["hindi"])
        voice_name = voices.get(voice_key, voices["male_1"])

        # Adjust rate and pitch based on emotion
        rate, pitch = self._emotion_params(emotion)

        out_path = os.path.join(self.cfg.TEMP_DIR, f"tts_{uuid.uuid4().hex}.mp3")

        communicate = edge_tts.Communicate(
            text=text,
            voice=voice_name,
            rate=rate,
            pitch=pitch,
        )
        await communicate.save(out_path)
        return out_path

    def _emotion_params(self, emotion: str):
        """Return (rate, pitch) SSML modifiers for edge-tts."""
        mapping = {
            "happy":    ("+10%",  "+5Hz"),
            "angry":    ("+15%",  "-5Hz"),
            "sad":      ("-15%",  "-8Hz"),
            "shocked":  ("+20%",  "+10Hz"),
            "dramatic": ("-5%",   "-3Hz"),
            "shy":      ("-10%",  "+8Hz"),
            "evil":     ("-10%",  "-10Hz"),
            "crying":   ("-20%",  "+5Hz"),
            "love":     ("-5%",   "+5Hz"),
            "neutral":  ("+0%",   "+0Hz"),
        }
        return mapping.get(emotion, ("+0%", "+0Hz"))