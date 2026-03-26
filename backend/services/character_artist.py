"""
Draws cute cartoon food-item characters using Pillow.
Generates multiple mouth-state variants for animation.
"""
from PIL import Image, ImageDraw, ImageFilter
import math
from config import Config


# ── Helpers ────────────────────────────────────
def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def darken(rgb, factor=0.7):
    return tuple(max(0, int(c * factor)) for c in rgb)


def lighten(rgb, factor=1.3):
    return tuple(min(255, int(c * factor)) for c in rgb)


def rgba(rgb, a=255):
    return rgb + (a,)


# ── Main Artist Class ─────────────────────────
class CharacterArtist:

    def __init__(self):
        self.cfg = Config()
        self.size = self.cfg.CHARACTER_SIZE

    # ────────────────────────────────────────────
    def generate_character_states(self, name: str, color_hint: str = "") -> dict:
        """
        Returns dict of PIL Images:
          { "closed": Image, "half": Image, "open": Image,
            "happy": Image, "angry": Image, "shocked": Image, "sad": Image }
        """
        preset = self._resolve_preset(name, color_hint)
        states = {}
        # Mouth states for lip-sync
        for mouth in ("closed", "half", "open"):
            states[mouth] = self._draw(preset, mouth_state=mouth, expression="neutral")
        # Expression variants
        for expr in ("happy", "angry", "shocked", "sad", "love", "shy", "evil", "crying"):
            states[expr] = self._draw(preset, mouth_state="closed", expression=expr)
        return states

    # ────────────────────────────────────────────
    def _resolve_preset(self, name: str, color_hint: str) -> dict:
        key = name.lower().strip()
        for preset_key, preset_val in Config.FOOD_PRESETS.items():
            if preset_key in key:
                return {**preset_val, "name": name}

        # Fallback: try to pick colour from hint
        colour_map = {
            "white": "#FAFAFA", "red": "#CC0000", "green": "#228B22",
            "brown": "#8B4513", "orange": "#FF8C00", "yellow": "#FFD700",
            "pink": "#FFB6C1", "golden": "#DAA520",
        }
        color = colour_map.get(color_hint.lower(), "#87CEEB")
        return {"shape": "circle", "color": color,
                "outline": "#555555", "accent": lighten(hex_to_rgb(color)),
                "name": name}

    # ────────────────────────────────────────────
    def _draw(self, preset: dict, mouth_state: str, expression: str) -> Image.Image:
        S = self.size
        img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        body_color = hex_to_rgb(preset["color"]) if isinstance(preset["color"], str) else preset["color"]
        outline_color = hex_to_rgb(preset["outline"]) if isinstance(preset["outline"], str) else preset["outline"]

        shape = preset.get("shape", "circle")
        margin = int(S * 0.08)

        # ── Body ──
        if shape == "circle":
            self._draw_circle_body(draw, S, margin, body_color, outline_color)
        elif shape == "oval":
            self._draw_oval_body(draw, S, margin, body_color, outline_color)
        elif shape == "triangle":
            self._draw_triangle_body(draw, S, margin, body_color, outline_color)
        elif shape == "rectangle":
            self._draw_rect_body(draw, S, margin, body_color, outline_color)
        elif shape == "chilli":
            self._draw_chilli_body(draw, S, margin, body_color, outline_color)
        else:
            self._draw_circle_body(draw, S, margin, body_color, outline_color)

        # ── Face ──
        face_cx = S // 2
        face_cy = int(S * 0.44) if shape != "chilli" else int(S * 0.42)

        self._draw_eyes(draw, S, face_cx, face_cy, expression)
        self._draw_eyebrows(draw, S, face_cx, face_cy, expression)
        self._draw_mouth(draw, S, face_cx, int(S * 0.58), mouth_state, expression)
        self._draw_blush(draw, S, face_cx, face_cy)

        # Slight shadow on bottom
        shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.ellipse([S*0.2, S*0.88, S*0.8, S*0.96], fill=(0, 0, 0, 40))
        shadow = shadow.filter(ImageFilter.GaussianBlur(8))
        img = Image.alpha_composite(shadow, img)

        return img

    # ── Body Shapes ───────────────────────────
    def _draw_circle_body(self, draw, S, m, color, outline):
        # Soft shadow
        draw.ellipse([m+6, m+6, S-m+6, S-m+6], fill=(0, 0, 0, 30))
        draw.ellipse([m, m, S-m, S-m], fill=rgba(color), outline=rgba(outline), width=4)
        # Highlight
        hs = int(S * 0.15)
        draw.ellipse([m+hs, m+hs//2, m+hs*3, m+hs*2],
                     fill=rgba(lighten(color, 1.15), 120))

    def _draw_oval_body(self, draw, S, m, color, outline):
        top_off = int(S * 0.12)
        draw.ellipse([m, m+top_off, S-m, S-m], fill=rgba(color), outline=rgba(outline), width=4)
        hs = int(S * 0.12)
        draw.ellipse([m+hs, m+top_off+hs//2, m+hs*3, m+top_off+hs*2],
                     fill=rgba(lighten(color, 1.15), 100))

    def _draw_triangle_body(self, draw, S, m, color, outline):
        pts = [(S//2, m), (S-m, S-m), (m, S-m)]
        draw.polygon(pts, fill=rgba(color), outline=rgba(outline), width=4)

    def _draw_rect_body(self, draw, S, m, color, outline):
        r = int(S * 0.08)
        draw.rounded_rectangle([m, m+int(S*0.1), S-m, S-m],
                               radius=r, fill=rgba(color), outline=rgba(outline), width=4)

    def _draw_chilli_body(self, draw, S, m, color, outline):
        # Elongated teardrop shape
        body = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bd = ImageDraw.Draw(body)
        # Main body
        bd.ellipse([int(S*0.2), int(S*0.15), int(S*0.8), int(S*0.85)],
                   fill=rgba(color), outline=rgba(outline), width=4)
        # Tail (narrowing bottom)
        pts = [(S//2-int(S*0.08), int(S*0.75)),
               (S//2+int(S*0.08), int(S*0.75)),
               (S//2+int(S*0.02), int(S*0.95)),
               (S//2-int(S*0.02), int(S*0.95))]
        bd.polygon(pts, fill=rgba(color), outline=rgba(outline), width=3)
        # Stem
        bd.rectangle([S//2-8, int(S*0.08), S//2+8, int(S*0.18)],
                     fill=(34, 120, 34, 255), outline=(20, 80, 20), width=2)
        img_ref = body
        draw.bitmap((0, 0), img_ref.split()[3], fill=None)
        # We actually composite onto the main image differently
        # So let's just draw directly
        draw.ellipse([int(S*0.2), int(S*0.15), int(S*0.8), int(S*0.85)],
                     fill=rgba(color), outline=rgba(outline), width=4)
        pts2 = [(S//2-int(S*0.06), int(S*0.78)),
                (S//2+int(S*0.06), int(S*0.78)),
                (S//2+int(S*0.01), int(S*0.94)),
                (S//2-int(S*0.01), int(S*0.94))]
        draw.polygon(pts2, fill=rgba(color))
        # Stem on top
        draw.rounded_rectangle([S//2-10, int(S*0.06), S//2+10, int(S*0.19)],
                               radius=5, fill=(34, 139, 34, 255))

    # ── Eyes ──────────────────────────────────
    def _draw_eyes(self, draw, S, cx, cy, expression):
        gap = int(S * 0.14)
        er = int(S * 0.055)  # eye radius

        for side in (-1, 1):
            ex = cx + side * gap

            if expression == "shocked":
                # Bigger eyes
                r = int(er * 1.5)
                draw.ellipse([ex-r, cy-r, ex+r, cy+r], fill="white", outline="#222", width=3)
                pr = int(r * 0.5)
                draw.ellipse([ex-pr, cy-pr, ex+pr, cy+pr], fill="#111")
                draw.ellipse([ex-pr//2+3, cy-pr//2-3, ex+pr//2+3, cy+pr//2-3], fill="white")
            elif expression in ("angry", "evil"):
                draw.ellipse([ex-er, cy-er, ex+er, cy+er], fill="white", outline="#222", width=3)
                pr = int(er * 0.55)
                # Pupils shifted down
                draw.ellipse([ex-pr, cy-pr+3, ex+pr, cy+pr+3], fill="#111")
                draw.ellipse([ex-pr//3+2, cy-pr//3, ex+pr//3+2, cy+pr//3], fill="white")
            elif expression == "crying":
                draw.ellipse([ex-er, cy-er, ex+er, cy+er], fill="white", outline="#222", width=3)
                pr = int(er * 0.45)
                draw.ellipse([ex-pr, cy-pr, ex+pr, cy+pr], fill="#111")
                # Tear
                tear_y = cy + er + 5
                draw.ellipse([ex-4, tear_y, ex+4, tear_y+15], fill=(100, 180, 255, 200))
            elif expression == "love":
                # Heart eyes
                self._draw_heart(draw, ex, cy, int(er*1.2), fill=(255, 50, 80))
            elif expression == "shy":
                # Semicircle (looking down)
                draw.ellipse([ex-er, cy-er, ex+er, cy+er], fill="white", outline="#222", width=3)
                pr = int(er * 0.45)
                draw.ellipse([ex-pr, cy, ex+pr, cy+pr], fill="#111")
            else:
                # Normal / happy / sad
                draw.ellipse([ex-er, cy-er, ex+er, cy+er], fill="white", outline="#222", width=3)
                pr = int(er * 0.5)
                draw.ellipse([ex-pr, cy-pr, ex+pr, cy+pr], fill="#111")
                # Highlight
                draw.ellipse([ex-pr//2+3, cy-pr//2-3, ex+pr//2+3, cy+pr//2-3], fill="white")

    def _draw_heart(self, draw, cx, cy, size, fill):
        s = size
        draw.ellipse([cx-s, cy-s, cx, cy], fill=fill)
        draw.ellipse([cx, cy-s, cx+s, cy], fill=fill)
        pts = [(cx-s, cy-s//4), (cx, cy+s), (cx+s, cy-s//4)]
        draw.polygon(pts, fill=fill)

    # ── Eyebrows ──────────────────────────────
    def _draw_eyebrows(self, draw, S, cx, cy, expression):
        gap = int(S * 0.14)
        er = int(S * 0.055)
        brow_y = cy - er - int(S * 0.04)
        brow_len = int(S * 0.06)

        for side in (-1, 1):
            bx = cx + side * gap

            if expression in ("angry", "evil"):
                # V-shaped angry brows
                inner_y = brow_y + 8 * side  # inner side lower (angry)
                draw.line([bx - brow_len, brow_y - 4 * side,
                           bx + brow_len, brow_y + 4 * side],
                          fill="#333", width=4)
            elif expression == "sad":
                draw.arc([bx - brow_len, brow_y - 8, bx + brow_len, brow_y + 8],
                         start=200 if side == -1 else 320,
                         end=340 if side == -1 else 220,
                         fill="#333", width=3)
            elif expression in ("happy", "love"):
                draw.arc([bx - brow_len, brow_y - 10, bx + brow_len, brow_y + 2],
                         start=200, end=340, fill="#333", width=3)
            elif expression == "shocked":
                draw.line([bx - brow_len, brow_y - 10,
                           bx + brow_len, brow_y - 10], fill="#333", width=4)
            else:
                # Neutral subtle brow
                draw.arc([bx - brow_len, brow_y - 6, bx + brow_len, brow_y + 6],
                         start=210, end=330, fill="#444", width=3)

    # ── Mouth ─────────────────────────────────
    def _draw_mouth(self, draw, S, cx, cy, mouth_state, expression):
        if expression == "shocked":
            # Big O mouth
            r = int(S * 0.06)
            draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill="#CC3333", outline="#333", width=2)
            return
        if expression == "angry":
            # Zigzag / frown
            w = int(S * 0.1)
            draw.arc([cx-w, cy-int(S*0.04), cx+w, cy+int(S*0.06)],
                     start=180, end=360, fill="#333", width=4)
            return
        if expression == "sad" or expression == "crying":
            w = int(S * 0.08)
            draw.arc([cx-w, cy-int(S*0.02), cx+w, cy+int(S*0.06)],
                     start=180, end=360, fill="#333", width=3)
            return
        if expression == "love" or expression == "shy":
            # Small smile
            w = int(S * 0.06)
            draw.arc([cx-w, cy-int(S*0.02), cx+w, cy+int(S*0.04)],
                     start=0, end=180, fill="#CC3333", width=3)
            return
        if expression == "evil":
            # Smirk
            w = int(S * 0.1)
            draw.arc([cx-w, cy-int(S*0.01), cx+w, cy+int(S*0.05)],
                     start=0, end=180, fill="#333", width=4)
            return

        # ── Lip-sync mouth states ──
        if mouth_state == "closed":
            w = int(S * 0.08)
            draw.arc([cx-w, cy-int(S*0.02), cx+w, cy+int(S*0.04)],
                     start=0, end=180, fill="#333", width=3)
        elif mouth_state == "half":
            w = int(S * 0.06)
            h = int(S * 0.03)
            draw.ellipse([cx-w, cy-h, cx+w, cy+h], fill="#CC3333", outline="#333", width=2)
        elif mouth_state == "open":
            w = int(S * 0.08)
            h = int(S * 0.05)
            draw.ellipse([cx-w, cy-h, cx+w, cy+h], fill="#CC3333", outline="#333", width=2)
            # Tongue
            tw = int(S * 0.04)
            th = int(S * 0.03)
            draw.ellipse([cx-tw, cy+h-th, cx+tw, cy+h+th//2], fill="#FF6666")

    # ── Blush ─────────────────────────────────
    def _draw_blush(self, draw, S, cx, cy):
        gap = int(S * 0.18)
        r = int(S * 0.035)
        blush_y = cy + int(S * 0.07)
        for side in (-1, 1):
            bx = cx + side * gap
            draw.ellipse([bx-r, blush_y-r, bx+r, blush_y+r],
                         fill=(255, 160, 160, 80))