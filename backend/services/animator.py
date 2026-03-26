"""
Creates per-frame animation by analysing audio amplitude and
switching between mouth states on the character image.
Also applies motion (breathing / bounce / emphasis).
"""
import numpy as np
import math
import os
from PIL import Image
from config import Config

try:
    import librosa
    HAS_LIBROSA = True
except ImportError:
    HAS_LIBROSA = False

try:
    import soundfile as sf
    HAS_SF = True
except ImportError:
    HAS_SF = False


class Animator:

    def __init__(self):
        self.cfg = Config()
        self.fps = self.cfg.FPS

    # ────────────────────────────────────────────
    def create_talking_frames(self, character_states: dict,
                              audio_path: str,
                              emotion: str = "neutral") -> list[Image.Image]:
        """
        Given character image states and an audio file,
        return a list of PIL Images (one per video frame) with
        lip-sync and motion applied.
        """
        amplitude_per_frame = self._analyse_audio(audio_path)
        n_frames = len(amplitude_per_frame)

        frames = []
        for i in range(n_frames):
            amp = amplitude_per_frame[i]
            mouth = self._amplitude_to_mouth(amp)

            # Choose base image: use expression image if emotion matches, else mouth state
            if emotion in character_states and mouth == "closed":
                base_img = character_states[emotion].copy()
            else:
                base_img = character_states.get(mouth, character_states["closed"]).copy()

            # Apply motion transform
            base_img = self._apply_motion(base_img, i, n_frames, amp, emotion)

            frames.append(base_img)

        return frames

    # ────────────────────────────────────────────
    def create_idle_frames(self, character_states: dict,
                           duration_sec: float,
                           emotion: str = "neutral") -> list[Image.Image]:
        """Create idle animation frames (character not talking)."""
        n_frames = max(1, int(duration_sec * self.fps))
        img = character_states.get(emotion, character_states["closed"])

        frames = []
        for i in range(n_frames):
            frame = img.copy()
            frame = self._apply_idle_motion(frame, i, n_frames)
            frames.append(frame)
        return frames

    # ────────────────────────────────────────────
    def _analyse_audio(self, audio_path: str) -> list[float]:
        """Return normalized amplitude for each video frame."""
        if HAS_LIBROSA:
            y, sr = librosa.load(audio_path, sr=22050, mono=True)
        elif HAS_SF:
            y, sr = sf.read(audio_path)
            if y.ndim > 1:
                y = y.mean(axis=1)
        else:
            # Fallback: generate fake alternating amplitudes
            # (assumes ~3 seconds)
            n = self.fps * 3
            return [abs(math.sin(i * 0.5)) * 0.8 for i in range(n)]

        hop = sr // self.fps
        n_frames = len(y) // hop
        amplitudes = []

        for i in range(n_frames):
            chunk = y[i * hop: (i + 1) * hop]
            rms = float(np.sqrt(np.mean(chunk ** 2)))
            amplitudes.append(rms)

        if not amplitudes:
            return [0.0]

        # Normalize to 0-1
        mx = max(amplitudes) if max(amplitudes) > 0 else 1.0
        amplitudes = [a / mx for a in amplitudes]
        return amplitudes

    # ────────────────────────────────────────────
    def _amplitude_to_mouth(self, amp: float) -> str:
        if amp < 0.15:
            return "closed"
        elif amp < 0.45:
            return "half"
        else:
            return "open"

    # ────────────────────────────────────────────
    def _apply_motion(self, img: Image.Image, frame_idx: int,
                      total_frames: int, amplitude: float,
                      emotion: str) -> Image.Image:
        """Apply breathing + bounce + emphasis motion."""
        S = img.size[0]
        t = frame_idx / max(total_frames, 1)

        # Breathing: subtle scale oscillation
        breath = 1.0 + 0.015 * math.sin(frame_idx * 0.15)

        # Bounce when speaking
        bounce_y = -int(amplitude * 8)

        # Emphasis pulse
        scale = breath + amplitude * 0.03

        # Slight tilt
        tilt = math.sin(frame_idx * 0.1) * 2 * amplitude

        # Apply transforms
        new_size = (int(S * scale), int(S * scale))
        resized = img.resize(new_size, Image.LANCZOS)
        if abs(tilt) > 0.3:
            resized = resized.rotate(tilt, resample=Image.BICUBIC,
                                     expand=False, center=(new_size[0]//2, new_size[1]//2))

        # Center back on original canvas
        canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        offset_x = (S - new_size[0]) // 2
        offset_y = (S - new_size[1]) // 2 + bounce_y
        canvas.paste(resized, (offset_x, offset_y), resized)
        return canvas

    # ────────────────────────────────────────────
    def _apply_idle_motion(self, img: Image.Image, frame_idx: int,
                           total_frames: int) -> Image.Image:
        """Gentle breathing for idle characters."""
        S = img.size[0]
        breath = 1.0 + 0.01 * math.sin(frame_idx * 0.12)
        new_size = (int(S * breath), int(S * breath))
        resized = img.resize(new_size, Image.LANCZOS)
        canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        offset_x = (S - new_size[0]) // 2
        offset_y = (S - new_size[1]) // 2
        canvas.paste(resized, (offset_x, offset_y), resized)
        return canvas