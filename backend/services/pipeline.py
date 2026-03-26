"""
Orchestrates the entire video generation pipeline.
"""
import os
import uuid
import asyncio
from typing import Callable, Optional

from services.story_generator import StoryGenerator
from services.character_artist import CharacterArtist
from services.tts_service import TTSService
from services.animator import Animator
from services.video_composer import VideoComposer
from config import Config


class VideoPipeline:

    def __init__(self):
        self.story_gen = StoryGenerator()
        self.artist = CharacterArtist()
        self.tts = TTSService()
        self.animator = Animator()
        self.composer = VideoComposer()
        self.cfg = Config()

    # ────────────────────────────────────────────
    async def generate(self, concept: str, style: str = "cartoon",
                       duration: str = "short", language: str = "hindi",
                       voice_style: str = "dramatic", job_id: str = "",
                       progress_callback: Optional[Callable] = None) -> str:
        """
        Full pipeline: concept → video file path.
        """
        def update(pct, msg):
            if progress_callback:
                progress_callback(pct, msg)
            print(f"[{pct}%] {msg}")

        # ── Step 1: Generate Script ──
        update(5, "🧠 Generating script with AI...")
        script = await self.story_gen.generate(
            concept=concept,
            duration=duration,
            language=language,
            style=voice_style,
        )
        update(15, f"📝 Script ready: {script['title']} — {len(script['scenes'])} scenes")

        # ── Step 2: Generate Character Images ──
        update(20, "🎨 Drawing characters...")
        character_images = {}  # char_id -> {mouth_states + expressions}
        for char in script["characters"]:
            char_id = char["id"]
            character_images[char_id] = self.artist.generate_character_states(
                name=char["name"],
                color_hint=char.get("color_hint", ""),
            )
        update(35, f"🎨 {len(character_images)} characters created")

        # ── Step 3: Generate TTS Audio for each scene ──
        update(40, "🎤 Generating voices...")
        scene_audio = {}  # scene_id -> audio_path

        char_voice_map = {c["id"]: c.get("voice", "male_1") for c in script["characters"]}

        for i, scene in enumerate(script["scenes"]):
            sid = scene["scene_id"]
            char_id = scene["character_id"]
            voice_key = char_voice_map.get(char_id, "male_1")

            audio_path = await self.tts.synthesize(
                text=scene["dialogue"],
                voice_key=voice_key,
                language=language,
                emotion=scene.get("emotion", "neutral"),
            )
            scene_audio[sid] = audio_path

            pct = 40 + int(25 * (i + 1) / len(script["scenes"]))
            update(pct, f"🎤 Voice {i+1}/{len(script['scenes'])} done")

        # ── Step 4: Animate Characters ──
        update(65, "🎬 Animating characters...")
        scene_clips = []

        for i, scene in enumerate(script["scenes"]):
            sid = scene["scene_id"]
            char_id = scene["character_id"]
            emotion = scene.get("emotion", "neutral")
            audio_path = scene_audio[sid]

            # Get character states
            char_states = character_images.get(char_id,
                            list(character_images.values())[0])

            # Create talking animation frames
            frames = self.animator.create_talking_frames(
                character_states=char_states,
                audio_path=audio_path,
                emotion=emotion,
            )

            # Find character name
            char_name = next(
                (c["name"] for c in script["characters"] if c["id"] == char_id),
                "Character"
            )

            # Compose scene
            scene_clip = self.composer.compose_scene(
                frames=frames,
                audio_path=audio_path,
                character_name=char_name,
                dialogue=scene["dialogue"],
                emoji=scene.get("emoji", ""),
                bg_mood=script.get("background_mood", "default"),
                char_position="center",
            )
            scene_clips.append(scene_clip)

            pct = 65 + int(25 * (i + 1) / len(script["scenes"]))
            update(pct, f"🎬 Scene {i+1}/{len(script['scenes'])} composed")

        # ── Step 5: Compose Final Video ──
        update(92, "🎞️ Rendering final video...")
        output_name = f"reel_{job_id or uuid.uuid4().hex[:8]}"
        video_path = self.composer.compose_final(scene_clips, output_name)
        update(98, "✅ Cleaning up...")

        # Clean temp files
        for path in scene_audio.values():
            try:
                os.remove(path)
            except OSError:
                pass

        update(100, "🎉 Video ready!")
        return video_path