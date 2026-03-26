"""
Composes the final 9:16 video from animated frames, audio, subtitles.
Uses MoviePy + Pillow.
"""
import os
import uuid
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import (
    ImageSequenceClip, AudioFileClip, CompositeVideoClip,
    concatenate_videoclips, CompositeAudioClip, ColorClip, TextClip
)
from moviepy.video.fx.all import fadein, fadeout
from config import Config


class VideoComposer:

    def __init__(self):
        self.cfg = Config()
        self.W = self.cfg.VIDEO_WIDTH
        self.H = self.cfg.VIDEO_HEIGHT
        self.fps = self.cfg.FPS

    # ────────────────────────────────────────────
    def compose_scene(self, frames: list, audio_path: str,
                      character_name: str, dialogue: str,
                      emoji: str, bg_mood: str,
                      char_position: str = "center") -> dict:
        """
        Create a scene clip. Returns {clip, duration}.
        """
        # Load audio to get duration
        audio = AudioFileClip(audio_path)
        duration = audio.duration

        # Add a small padding
        total_duration = duration + 0.4

        # Extend frames if needed
        target_frames = int(total_duration * self.fps)
        while len(frames) < target_frames:
            frames.append(frames[-1] if frames else
                          Image.new("RGBA", (self.cfg.CHARACTER_SIZE,)*2, (0,0,0,0)))
        frames = frames[:target_frames]

        # Render each frame onto the full video canvas
        bg_colors = self._get_bg_colors(bg_mood)
        rendered_frames = []

        for i, char_frame in enumerate(frames):
            canvas = self._render_canvas(
                char_frame, character_name, dialogue, emoji,
                bg_colors, i, target_frames, char_position
            )
            rendered_frames.append(np.array(canvas.convert("RGB")))

        # Create video clip
        video = ImageSequenceClip(rendered_frames, fps=self.fps)
        video = video.set_audio(audio)

        # Fade in/out
        video = fadein(video, 0.2)
        video = fadeout(video, 0.2)

        return {"clip": video, "duration": total_duration}

    # ────────────────────────────────────────────
    def compose_final(self, scene_clips: list, output_name: str) -> str:
        """Concatenate all scene clips and export."""
        clips = [s["clip"] for s in scene_clips]
        final = concatenate_videoclips(clips, method="compose")

        out_path = os.path.join(self.cfg.OUTPUT_DIR, f"{output_name}.mp4")

        final.write_videofile(
            out_path,
            fps=self.fps,
            codec="libx264",
            audio_codec="aac",
            preset="medium",
            bitrate="5000k",
            threads=4,
            logger=None,
        )

        # Clean up
        final.close()
        for s in scene_clips:
            s["clip"].close()

        return out_path

    # ────────────────────────────────────────────
    def _render_canvas(self, char_frame: Image.Image,
                       char_name: str, dialogue: str, emoji: str,
                       bg_colors: tuple, frame_idx: int,
                       total_frames: int, position: str) -> Image.Image:
        """Render a single full-resolution frame."""
        W, H = self.W, self.H
        canvas = Image.new("RGB", (W, H))
        draw = ImageDraw.Draw(canvas)

        # ── Background gradient ──
        self._draw_gradient(draw, W, H, bg_colors)

        # ── Decorative circles (background decoration) ──
        self._draw_decorations(draw, W, H, frame_idx)

        # ── Character ──
        char_size = self.cfg.CHARACTER_RENDER_SIZE
        char_resized = char_frame.resize((char_size, char_size), Image.LANCZOS)

        if position == "center":
            cx = (W - char_size) // 2
            cy = int(H * 0.28)
        elif position == "left":
            cx = int(W * 0.05)
            cy = int(H * 0.28)
        elif position == "right":
            cx = int(W * 0.95) - char_size
            cy = int(H * 0.28)
        else:
            cx = (W - char_size) // 2
            cy = int(H * 0.28)

        canvas.paste(char_resized, (cx, cy), char_resized)

        # ── Character Name Label ──
        self._draw_name_label(draw, char_name, cx, cy, char_size, W)

        # ── Subtitle ──
        self._draw_subtitle(canvas, dialogue, emoji, W, H, frame_idx, total_frames)

        return canvas

    # ────────────────────────────────────────────
    def _draw_gradient(self, draw, W, H, colors):
        """Draw vertical gradient background."""
        if len(colors) < 2:
            draw.rectangle([0, 0, W, H], fill=colors[0])
            return

        r1, g1, b1 = self._hex_to_rgb(colors[0])
        r2, g2, b2 = self._hex_to_rgb(colors[1])

        for y in range(H):
            ratio = y / H
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            draw.line([(0, y), (W, y)], fill=(r, g, b))

    # ────────────────────────────────────────────
    def _draw_decorations(self, draw, W, H, frame_idx):
        """Draw subtle animated decorative elements."""
        import math
        alpha_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ad = ImageDraw.Draw(alpha_layer)

        for i in range(5):
            x = int((W * 0.2 * i + frame_idx * 0.5) % W)
            y = int(H * (0.1 + 0.15 * i))
            r = 30 + i * 10
            ad.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 255, 15))

    # ────────────────────────────────────────────
    def _draw_name_label(self, draw, name, cx, cy, char_size, W):
        """Draw character name below the character."""
        font = self._get_font(32, bold=True)
        label_y = cy + char_size + 10

        # Text with background
        bbox = draw.textbbox((0, 0), name, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        label_x = cx + char_size // 2 - tw // 2

        # Background pill
        pad = 12
        draw.rounded_rectangle(
            [label_x - pad, label_y - pad//2,
             label_x + tw + pad, label_y + th + pad//2],
            radius=20, fill=(0, 0, 0, 180)
        )
        draw.text((label_x, label_y), name, font=font, fill="white")

    # ────────────────────────────────────────────
    def _draw_subtitle(self, canvas: Image.Image, text: str,
                       emoji: str, W: int, H: int,
                       frame_idx: int, total_frames: int):
        """Draw styled subtitle at the bottom."""
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        full_text = f"{emoji} {text} {emoji}" if emoji else text
        font = self._get_font(42, bold=True)

        # Word wrap
        lines = self._wrap_text(draw, full_text, font, W - 120)
        line_height = 52
        total_text_height = len(lines) * line_height

        # Background box
        box_y = int(H * 0.72)
        box_pad = 20
        draw.rounded_rectangle(
            [40, box_y - box_pad,
             W - 40, box_y + total_text_height + box_pad],
            radius=25,
            fill=(0, 0, 0, 180),
        )

        # Draw text (centered, with outline for readability)
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            tw = bbox[2] - bbox[0]
            tx = (W - tw) // 2
            ty = box_y + i * line_height

            # Outline
            for dx in (-2, 0, 2):
                for dy in (-2, 0, 2):
                    draw.text((tx + dx, ty + dy), line, font=font, fill="black")
            # Main text
            draw.text((tx, ty), line, font=font, fill="white")

        canvas.paste(Image.alpha_composite(
            canvas.convert("RGBA"), overlay
        ).convert("RGB"), (0, 0))

    # ────────────────────────────────────────────
    def _wrap_text(self, draw, text, font, max_width):
        words = text.split()
        lines = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines if lines else [text]

    # ────────────────────────────────────────────
    def _get_font(self, size, bold=False):
        # Try common system fonts
        font_names = [
            "NotoSansDevanagari-Bold.ttf",
            "NotoSans-Bold.ttf",
            "DejaVuSans-Bold.ttf",
            "Arial-Bold.ttf" if bold else "Arial.ttf",
        ]
        for name in font_names:
            # Check in assets/fonts
            path = os.path.join(self.cfg.FONT_DIR, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
            # Check system
            try:
                return ImageFont.truetype(name, size)
            except (OSError, IOError):
                continue
        return ImageFont.load_default()

    # ────────────────────────────────────────────
    def _get_bg_colors(self, mood: str):
        presets = {
            "dramatic": ("#1a0a2e", "#302b63"),
            "funny":    ("#ff9a9e", "#fecfef"),
            "romantic": ("#ee9ca7", "#ffdde1"),
            "sad":      ("#2c3e50", "#4ca1af"),
            "angry":    ("#cb2d3e", "#ef473a"),
            "happy":    ("#f7971e", "#ffd200"),
            "default":  ("#0f0c29", "#302b63"),
        }
        return presets.get(mood, presets["default"])

    def _hex_to_rgb(self, h):
        h = h.lstrip("#")
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))