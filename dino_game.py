import json
import os
import random
import tkinter as tk
from pathlib import Path

try:
    import winsound
except ImportError:
    winsound = None

BASE_DIR = Path(__file__).resolve().parent
SETTINGS_PATH = BASE_DIR / "setting.json"

DEFAULT_SETTINGS = {
    "theme": "light",
    "high_score": 0,
    "initial_speed": 7.0,
    "max_speed": 15.0,
    "speed_increment": 0.0018,
    "gravity": 0.72,
    "jump_strength": -13.2,
    "sound_enabled": True,
}

THEMES = {
    "light": {
        "window_bg": "#F7F7F7",
        "card_bg": "#FFFFFF",
        "header_bg": "#FFFFFF",
        "border": "#E5E7EB",
        "text": "#202124",
        "muted": "#5F6368",
        "sky": "#FFFFFF",
        "ground": "#535353",
        "pebble": "#9AA0A6",
        "cloud": "#E8EAED",
        "cloud_outline": "#DADCE0",
        "dino": "#2F3542",
        "dino_shade": "#1E222B",
        "dino_belly": "#57606F",
        "dino_eye": "#FFFFFF",
        "cactus": "#2E7D32",
        "cactus_light": "#4CAF50",
        "bird": "#3C4043",
        "bird_wing": "#5F6368",
        "celestial": "#FBC02D",
        "star": "#FFFFFF",
        "switch_bg": "#E5E7EB",
        "switch_knob": "#FFFFFF",
        "accent": "#34C759",
        "overlay_bg": "#FFFFFF",
        "btn_bg": "#202124",
        "btn_fg": "#FFFFFF",
    },
    "dark": {
        "window_bg": "#121316",
        "card_bg": "#1A1C22",
        "header_bg": "#1A1C22",
        "border": "#2D313B",
        "text": "#F1F3F4",
        "muted": "#9AA0A6",
        "sky": "#1A1C22",
        "ground": "#9AA0A6",
        "pebble": "#5F6368",
        "cloud": "#2C303A",
        "cloud_outline": "#383D49",
        "dino": "#E8EAED",
        "dino_shade": "#B0B7C3",
        "dino_belly": "#CBD2D9",
        "dino_eye": "#1A1C22",
        "cactus": "#58D68D",
        "cactus_light": "#82E0AA",
        "bird": "#D2D6DC",
        "bird_wing": "#9AA0A6",
        "celestial": "#F4F6F8",
        "star": "#FDE68A",
        "switch_bg": "#34C759",
        "switch_knob": "#FFFFFF",
        "accent": "#34C759",
        "overlay_bg": "#1A1C22",
        "btn_bg": "#34C759",
        "btn_fg": "#0B1F11",
    },
}

# Pixel-art T-Rex sprites (16 cols x 17 rows for standing/running/jump, 22x11 for duck)
DINO_RUN_1 = [
    "........1111111.",
    ".......11E111111",
    ".......111111111",
    ".......111111111",
    ".......11111....",
    ".......11111111.",
    "1......111111...",
    "11....111221111.",
    "111..1111221..1.",
    "111111111221....",
    ".11111111221....",
    "..111111111.....",
    "...1111111......",
    "...11...11......",
    "...1.....11.....",
    "...11.....11....",
    "................",
]

DINO_RUN_2 = [
    "........1111111.",
    ".......11E111111",
    ".......111111111",
    ".......111111111",
    ".......11111....",
    ".......11111111.",
    "1......111111...",
    "11....111221111.",
    "111..1111221..1.",
    "111111111221....",
    ".11111111221....",
    "..111111111.....",
    "...1111111......",
    "...11...11......",
    "....11...1......",
    ".....11..11.....",
    "................",
]

DINO_IDLE = [
    "........1111111.",
    ".......11E111111",
    ".......111111111",
    ".......111111111",
    ".......11111....",
    ".......11111111.",
    "1......111111...",
    "11....111221111.",
    "111..1111221..1.",
    "111111111221....",
    ".11111111221....",
    "..111111111.....",
    "...1111111......",
    "...11...11......",
    "...11...11......",
    "...11...11......",
    "................",
]

DINO_DUCK_1 = [
    "..............1111111.",
    ".............11E111111",
    "11...........111111111",
    "1111111111111111111111",
    ".111111111222111111...",
    "..111111112221111111..",
    "...1111111111111..1...",
    "....111...11..........",
    "....11....111.........",
    "....111....11.........",
    "......................",
]

DINO_DUCK_2 = [
    "..............1111111.",
    ".............11E111111",
    "11...........111111111",
    "1111111111111111111111",
    ".111111111222111111...",
    "..111111112221111111..",
    "...1111111111111..1...",
    ".....11...11..........",
    ".....111..11..........",
    "......11..111.........",
    "......................",
]


def load_settings() -> dict:
    settings = DEFAULT_SETTINGS.copy()
    if SETTINGS_PATH.exists():
        try:
            with SETTINGS_PATH.open("r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                settings.update(data)
        except (OSError, json.JSONDecodeError):
            pass
    else:
        save_settings(settings)
    if settings.get("theme") not in THEMES:
        settings["theme"] = "light"
    return settings


def save_settings(settings: dict) -> None:
    try:
        with SETTINGS_PATH.open("w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
    except OSError:
        pass


class IOSSwitch(tk.Canvas):
    """Smooth animated iOS-style toggle switch."""

    def __init__(self, parent, initial_on=False, command=None, width=54, height=30, **kwargs):
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            **kwargs,
        )
        self.w = width
        self.h = height
        self.pad = 3
        self.radius = (height - 2 * self.pad) / 2
        self.is_on = bool(initial_on)
        self.command = command
        self.anim_pos = 1.0 if self.is_on else 0.0
        self.anim_job = None
        self.track_off = "#D1D5DB"
        self.track_on = "#34C759"
        self.knob_color = "#FFFFFF"
        self.bg_color = kwargs.get("bg", "#FFFFFF")

        self.bind("<Button-1>", self.toggle)
        self._draw()

    def set_bg(self, bg_color: str):
        self.bg_color = bg_color
        self.configure(bg=bg_color)
        self._draw()

    def toggle(self, _event=None):
        self.is_on = not self.is_on
        if self.command:
            self.command(self.is_on)
        self._animate()

    def _animate(self):
        if self.anim_job:
            self.after_cancel(self.anim_job)
            self.anim_job = None

        target = 1.0 if self.is_on else 0.0
        step = 0.22 if target > self.anim_pos else -0.22
        next_pos = self.anim_pos + step

        if (step > 0 and next_pos >= target) or (step < 0 and next_pos <= target):
            self.anim_pos = target
            self._draw()
            return

        self.anim_pos = next_pos
        self._draw()
        self.anim_job = self.after(16, self._animate)

    def _draw_round_rect(self, x1, y1, x2, y2, r, fill):
        self.create_oval(x1, y1, x1 + 2 * r, y1 + 2 * r, fill=fill, outline="")
        self.create_oval(x2 - 2 * r, y1, x2, y1 + 2 * r, fill=fill, outline="")
        self.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline="")

    def _lerp_color(self, c1: str, c2: str, t: float) -> str:
        r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
        r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _draw(self):
        self.delete("all")
        track_color = self._lerp_color(self.track_off, self.track_on, self.anim_pos)
        self._draw_round_rect(0, 0, self.w, self.h, self.h / 2, track_color)

        knob_d = self.h - 2 * self.pad
        travel = self.w - 2 * self.pad - knob_d
        kx = self.pad + travel * self.anim_pos
        ky = self.pad

        # Subtle shadow under knob
        self.create_oval(kx, ky + 1, kx + knob_d, ky + knob_d + 1, fill="#000000", stipple="gray25", outline="")
        self.create_oval(kx, ky, kx + knob_d, ky + knob_d, fill=self.knob_color, outline="")


class DinoGame:
    WIDTH = 900
    HEIGHT = 320
    GROUND_Y = 262
    DINO_X = 95
    PIXEL = 3

    def __init__(self, root: tk.Tk):
        self.root = root
        self.settings = load_settings()
        self.theme_name = self.settings.get("theme", "light")
        self.high_score = int(self.settings.get("high_score", 0))

        self.root.title("Dino Runner - Khủng Long Mất Mạng")
        self.root.resizable(False, False)

        # Game state
        self.state = "ready"  # ready, playing, paused, gameover
        self.score = 0.0
        self.speed = float(self.settings["initial_speed"])
        self.dino_y = float(self.GROUND_Y)
        self.dino_vy = 0.0
        self.is_ducking = False
        self.anim_tick = 0
        self.ground_offset = 0.0
        self.obstacles = []
        self.clouds = []
        self.stars = []
        self.pebbles = []
        self.spawn_cooldown = 55
        self.last_milestone = 0

        self._init_scenery()
        self._build_ui()
        self._apply_theme()
        self._bind_events()
        self._draw_frame()

        self.root.after(16, self._loop)

    def _init_scenery(self):
        self.clouds = [
            {"x": random.randint(80, self.WIDTH), "y": random.randint(45, 130), "s": random.uniform(0.75, 1.25)}
            for _ in range(4)
        ]
        self.stars = [
            {"x": random.randint(20, self.WIDTH - 20), "y": random.randint(20, 140), "r": random.choice([1, 1.5, 2])}
            for _ in range(22)
        ]
        self.pebbles = [
            {"x": random.randint(0, self.WIDTH), "w": random.randint(3, 12), "y": random.randint(6, 22)}
            for _ in range(24)
        ]

    def _build_ui(self):
        self.outer = tk.Frame(self.root, padx=18, pady=14)
        self.outer.pack(fill="both", expand=True)

        # Header card
        self.header = tk.Frame(self.outer, padx=16, pady=10, highlightthickness=1)
        self.header.pack(fill="x", pady=(0, 10))

        left_hdr = tk.Frame(self.header)
        left_hdr.pack(side="left")

        self.title_lbl = tk.Label(left_hdr, text="🦖 Dino Runner", font=("Segoe UI", 14, "bold"))
        self.title_lbl.pack(anchor="w")

        self.sub_lbl = tk.Label(
            left_hdr,
            text="Space / ↑ Nhảy  •  ↓ Cúi  •  P Tạm dừng",
            font=("Segoe UI", 9),
        )
        self.sub_lbl.pack(anchor="w")

        right_hdr = tk.Frame(self.header)
        right_hdr.pack(side="right")

        self.score_lbl = tk.Label(right_hdr, text="HI 00000   00000", font=("Consolas", 13, "bold"))
        self.score_lbl.pack(side="left", padx=(0, 18))

        self.theme_lbl = tk.Label(right_hdr, text="Dark", font=("Segoe UI", 10, "bold"))
        self.theme_lbl.pack(side="left", padx=(0, 8))

        self.switch = IOSSwitch(
            right_hdr,
            initial_on=(self.theme_name == "dark"),
            command=self._on_toggle_theme,
            width=54,
            height=30,
        )
        self.switch.pack(side="left")

        # Canvas container
        self.canvas_frame = tk.Frame(self.outer, highlightthickness=1)
        self.canvas_frame.pack()

        self.canvas = tk.Canvas(
            self.canvas_frame,
            width=self.WIDTH,
            height=self.HEIGHT,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()

    def _apply_theme(self):
        t = THEMES[self.theme_name]
        self.root.configure(bg=t["window_bg"])
        self.outer.configure(bg=t["window_bg"])
        self.header.configure(bg=t["header_bg"], highlightbackground=t["border"])
        for child in self.header.winfo_children():
            child.configure(bg=t["header_bg"])
        self.title_lbl.configure(bg=t["header_bg"], fg=t["text"])
        self.sub_lbl.configure(bg=t["header_bg"], fg=t["muted"])
        self.score_lbl.configure(bg=t["header_bg"], fg=t["text"])
        self.theme_lbl.configure(
            bg=t["header_bg"],
            fg=t["text"],
            text="🌙 Tối" if self.theme_name == "dark" else "☀️ Sáng",
        )
        self.switch.set_bg(t["header_bg"])
        self.canvas_frame.configure(highlightbackground=t["border"])
        self.canvas.configure(bg=t["sky"])

    def _on_toggle_theme(self, is_dark: bool):
        self.theme_name = "dark" if is_dark else "light"
        self.settings["theme"] = self.theme_name
        save_settings(self.settings)
        self._apply_theme()
        self._draw_frame()

    def _bind_events(self):
        self.root.bind("<space>", self._on_jump_key)
        self.root.bind("<Up>", self._on_jump_key)
        self.root.bind("<w>", self._on_jump_key)
        self.root.bind("<W>", self._on_jump_key)

        self.root.bind("<KeyPress-Down>", self._on_duck_press)
        self.root.bind("<KeyPress-s>", self._on_duck_press)
        self.root.bind("<KeyPress-S>", self._on_duck_press)
        self.root.bind("<KeyRelease-Down>", self._on_duck_release)
        self.root.bind("<KeyRelease-s>", self._on_duck_release)
        self.root.bind("<KeyRelease-S>", self._on_duck_release)

        self.root.bind("<p>", self._on_pause)
        self.root.bind("<P>", self._on_pause)
        self.root.bind("<r>", self._on_restart_key)
        self.root.bind("<R>", self._on_restart_key)

        self.canvas.bind("<Button-1>", self._on_canvas_click)

    def _beep(self, freq: int, dur: int):
        if winsound and self.settings.get("sound_enabled", True):
            try:
                winsound.Beep(freq, dur)
            except RuntimeError:
                pass

    def _on_canvas_click(self, _event=None):
        if self.state in ("ready", "gameover"):
            self._start_game()
        elif self.state == "playing":
            self._jump()

    def _on_jump_key(self, _event=None):
        if self.state in ("ready", "gameover"):
            self._start_game()
        elif self.state == "playing":
            self._jump()

    def _on_duck_press(self, _event=None):
        if self.state == "playing":
            self.is_ducking = True
            if self.dino_y < self.GROUND_Y:
                self.dino_vy = max(self.dino_vy, 9.5)

    def _on_duck_release(self, _event=None):
        self.is_ducking = False

    def _on_pause(self, _event=None):
        if self.state == "playing":
            self.state = "paused"
            self._draw_frame()
        elif self.state == "paused":
            self.state = "playing"

    def _on_restart_key(self, _event=None):
        self._start_game()

    def _start_game(self):
        self.state = "playing"
        self.score = 0.0
        self.speed = float(self.settings["initial_speed"])
        self.dino_y = float(self.GROUND_Y)
        self.dino_vy = 0.0
        self.is_ducking = False
        self.obstacles.clear()
        self.spawn_cooldown = 50
        self.last_milestone = 0
        self._beep(520, 45)

    def _jump(self):
        if self.dino_y >= self.GROUND_Y - 1:
            self.dino_vy = float(self.settings["jump_strength"])
            self.is_ducking = False
            self._beep(680, 35)

    def _spawn_obstacle(self):
        current_score = int(self.score)
        if current_score >= 120 and random.random() < 0.28:
            bird_heights = [self.GROUND_Y - 22, self.GROUND_Y - 52, self.GROUND_Y - 78]
            self.obstacles.append(
                {
                    "type": "bird",
                    "x": self.WIDTH + 30,
                    "y": random.choice(bird_heights),
                    "w": 42,
                    "h": 24,
                }
            )
            return

        kind = random.choice(["small", "tall", "cluster"])
        if kind == "small":
            w, h = 24, 42
        elif kind == "tall":
            w, h = 28, 58
        else:
            w, h = 52, 46

        self.obstacles.append(
            {
                "type": kind,
                "x": self.WIDTH + 30,
                "y": self.GROUND_Y - h,
                "w": w,
                "h": h,
            }
        )

    def _get_dino_bbox(self):
        if self.is_ducking and self.dino_y >= self.GROUND_Y - 1:
            w, h = 22 * self.PIXEL, 11 * self.PIXEL
            x1 = self.DINO_X + 6
            y1 = self.GROUND_Y - h + 6
            x2 = self.DINO_X + w - 8
            y2 = self.GROUND_Y - 2
        else:
            w, h = 16 * self.PIXEL, 17 * self.PIXEL
            x1 = self.DINO_X + 9
            y1 = self.dino_y - h + 8
            x2 = self.DINO_X + w - 10
            y2 = self.dino_y - 3
        return x1, y1, x2, y2

    def _check_collision(self) -> bool:
        dx1, dy1, dx2, dy2 = self._get_dino_bbox()
        for obs in self.obstacles:
            ox1 = obs["x"] + 5
            oy1 = obs["y"] + 4
            ox2 = obs["x"] + obs["w"] - 5
            oy2 = obs["y"] + obs["h"] - 2
            if dx1 < ox2 and dx2 > ox1 and dy1 < oy2 and dy2 > oy1:
                return True
        return False

    def _update(self):
        if self.state != "playing":
            return

        self.anim_tick += 1
        self.speed = min(
            float(self.settings["max_speed"]),
            self.speed + float(self.settings["speed_increment"]),
        )
        self.score += self.speed * 0.028

        milestone = int(self.score) // 100
        if milestone > self.last_milestone:
            self.last_milestone = milestone
            self._beep(880, 70)

        # Physics
        self.dino_vy += float(self.settings["gravity"])
        self.dino_y += self.dino_vy
        if self.dino_y >= self.GROUND_Y:
            self.dino_y = float(self.GROUND_Y)
            self.dino_vy = 0.0

        # Scenery
        self.ground_offset = (self.ground_offset + self.speed) % self.WIDTH
        for c in self.clouds:
            c["x"] -= self.speed * 0.18
            if c["x"] < -90:
                c["x"] = self.WIDTH + random.randint(20, 120)
                c["y"] = random.randint(45, 130)

        for p in self.pebbles:
            p["x"] -= self.speed
            if p["x"] < -20:
                p["x"] = self.WIDTH + random.randint(0, 60)
                p["w"] = random.randint(3, 12)

        # Obstacles
        self.spawn_cooldown -= 1
        if self.spawn_cooldown <= 0:
            self._spawn_obstacle()
            base_gap = max(36, int(72 - self.speed * 1.9))
            self.spawn_cooldown = random.randint(base_gap, base_gap + 38)

        for obs in self.obstacles:
            obs["x"] -= self.speed
        self.obstacles = [o for o in self.obstacles if o["x"] > -80]

        # Collision
        if self._check_collision():
            self.state = "gameover"
            self._beep(220, 120)
            final_score = int(self.score)
            if final_score > self.high_score:
                self.high_score = final_score
                self.settings["high_score"] = self.high_score
                save_settings(self.settings)

    def _draw_sprite(self, sprite, x, bottom_y, colors):
        rows = len(sprite)
        p = self.PIXEL
        top_y = bottom_y - rows * p
        for r, row in enumerate(sprite):
            for c, ch in enumerate(row):
                if ch == ".":
                    continue
                color = colors.get(ch)
                if color:
                    self.canvas.create_rectangle(
                        x + c * p,
                        top_y + r * p,
                        x + (c + 1) * p,
                        top_y + (r + 1) * p,
                        fill=color,
                        outline="",
                    )

    def _draw_cloud(self, x, y, s, t):
        self.canvas.create_oval(x, y, x + 36 * s, y + 20 * s, fill=t["cloud"], outline=t["cloud_outline"])
        self.canvas.create_oval(x + 14 * s, y - 10 * s, x + 48 * s, y + 18 * s, fill=t["cloud"], outline=t["cloud_outline"])
        self.canvas.create_oval(x + 30 * s, y - 2 * s, x + 64 * s, y + 20 * s, fill=t["cloud"], outline=t["cloud_outline"])
        self.canvas.create_rectangle(x + 16 * s, y + 4 * s, x + 50 * s, y + 20 * s, fill=t["cloud"], outline="")

    def _draw_cactus(self, obs, t):
        x, y, w, h = obs["x"], obs["y"], obs["w"], obs["h"]
        c_main = t["cactus"]
        c_hi = t["cactus_light"]

        if obs["type"] == "small":
            self.canvas.create_rectangle(x + 8, y, x + 16, y + h, fill=c_main, outline="")
            self.canvas.create_rectangle(x + 10, y + 2, x + 13, y + h - 2, fill=c_hi, outline="")
            self.canvas.create_rectangle(x + 2, y + 12, x + 8, y + 18, fill=c_main, outline="")
            self.canvas.create_rectangle(x + 2, y + 6, x + 6, y + 18, fill=c_main, outline="")
            self.canvas.create_rectangle(x + 16, y + 18, x + 22, y + 24, fill=c_main, outline="")
            self.canvas.create_rectangle(x + 18, y + 10, x + 22, y + 24, fill=c_main, outline="")
        elif obs["type"] == "tall":
            self.canvas.create_rectangle(x + 9, y, x + 19, y + h, fill=c_main, outline="")
            self.canvas.create_rectangle(x + 12, y + 2, x + 15, y + h - 2, fill=c_hi, outline="")
            self.canvas.create_rectangle(x + 2, y + 16, x + 9, y + 23, fill=c_main, outline="")
            self.canvas.create_rectangle(x + 2, y + 6, x + 7, y + 23, fill=c_main, outline="")
            self.canvas.create_rectangle(x + 19, y + 22, x + 26, y + 29, fill=c_main, outline="")
            self.canvas.create_rectangle(x + 21, y + 10, x + 26, y + 29, fill=c_main, outline="")
        else:
            # Cluster of two cacti
            self._draw_cactus({"type": "small", "x": x, "y": y + 8, "w": 24, "h": h - 8}, t)
            self._draw_cactus({"type": "tall", "x": x + 24, "y": y - 6, "w": 28, "h": h + 6}, t)

    def _draw_bird(self, obs, t):
        x, y = obs["x"], obs["y"]
        flap = (self.anim_tick // 8) % 2 == 0
        body = t["bird"]
        wing = t["bird_wing"]
        # Body & beak
        self.canvas.create_polygon(x, y + 10, x + 12, y + 6, x + 14, y + 14, fill=body, outline="")
        self.canvas.create_oval(x + 10, y + 6, x + 36, y + 18, fill=body, outline="")
        self.canvas.create_polygon(x + 32, y + 12, x + 42, y + 9, x + 34, y + 17, fill=body, outline="")
        if flap:
            self.canvas.create_polygon(x + 14, y + 8, x + 22, y - 8, x + 30, y + 8, fill=wing, outline="")
        else:
            self.canvas.create_polygon(x + 14, y + 14, x + 22, y + 28, x + 30, y + 14, fill=wing, outline="")

    def _draw_frame(self):
        t = THEMES[self.theme_name]
        self.canvas.delete("all")

        # Update score header
        self.score_lbl.configure(text=f"HI {self.high_score:05d}   {int(self.score):05d}")

        # Sky celestial
        if self.theme_name == "dark":
            for s in self.stars:
                r = s["r"]
                self.canvas.create_oval(s["x"] - r, s["y"] - r, s["x"] + r, s["y"] + r, fill=t["star"], outline="")
            # Crescent moon
            self.canvas.create_oval(790, 32, 834, 76, fill=t["celestial"], outline="")
            self.canvas.create_oval(804, 28, 846, 70, fill=t["sky"], outline="")
        else:
            self.canvas.create_oval(794, 34, 834, 74, fill=t["celestial"], outline="")

        # Clouds
        for c in self.clouds:
            self._draw_cloud(c["x"], c["y"], c["s"], t)

        # Ground
        self.canvas.create_line(0, self.GROUND_Y, self.WIDTH, self.GROUND_Y, fill=t["ground"], width=2)
        for p in self.pebbles:
            self.canvas.create_line(
                p["x"],
                self.GROUND_Y + p["y"],
                p["x"] + p["w"],
                self.GROUND_Y + p["y"],
                fill=t["pebble"],
                width=2,
            )

        # Obstacles
        for obs in self.obstacles:
            if obs["type"] == "bird":
                self._draw_bird(obs, t)
            else:
                self._draw_cactus(obs, t)

        # Dino sprite
        dino_colors = {"1": t["dino"], "2": t["dino_belly"], "E": t["dino_eye"]}
        if self.state == "gameover":
            sprite = DINO_IDLE
        elif self.is_ducking and self.dino_y >= self.GROUND_Y - 1:
            sprite = DINO_DUCK_1 if (self.anim_tick // 5) % 2 == 0 else DINO_DUCK_2
        elif self.dino_y < self.GROUND_Y - 1 or self.state == "ready":
            sprite = DINO_IDLE
        else:
            sprite = DINO_RUN_1 if (self.anim_tick // 5) % 2 == 0 else DINO_RUN_2

        self._draw_sprite(sprite, self.DINO_X, self.dino_y, dino_colors)

        # Overlays
        if self.state == "ready":
            self.canvas.create_text(
                self.WIDTH // 2,
                self.HEIGHT // 2 - 22,
                text="NHẤN SPACE HOẶC CLICK ĐỂ BẮT ĐẦU",
                font=("Segoe UI", 16, "bold"),
                fill=t["text"],
            )
            self.canvas.create_text(
                self.WIDTH // 2,
                self.HEIGHT // 2 + 10,
                text="Chuyển theme Sáng / Tối bằng công tắc iOS góc trên bên phải",
                font=("Segoe UI", 10),
                fill=t["muted"],
            )
        elif self.state == "paused":
            self.canvas.create_text(
                self.WIDTH // 2,
                self.HEIGHT // 2 - 12,
                text="TẠM DỪNG",
                font=("Segoe UI", 22, "bold"),
                fill=t["text"],
            )
            self.canvas.create_text(
                self.WIDTH // 2,
                self.HEIGHT // 2 + 18,
                text="Nhấn P để tiếp tục",
                font=("Segoe UI", 11),
                fill=t["muted"],
            )
        elif self.state == "gameover":
            self.canvas.create_text(
                self.WIDTH // 2,
                self.HEIGHT // 2 - 30,
                text="GAME OVER",
                font=("Segoe UI", 24, "bold"),
                fill=t["text"],
            )
            self.canvas.create_text(
                self.WIDTH // 2,
                self.HEIGHT // 2 + 2,
                text=f"Điểm: {int(self.score)}   •   Kỷ lục: {self.high_score}",
                font=("Segoe UI", 12),
                fill=t["muted"],
            )
            self.canvas.create_text(
                self.WIDTH // 2,
                self.HEIGHT // 2 + 30,
                text="Nhấn Space / R hoặc click để chơi lại",
                font=("Segoe UI", 11, "bold"),
                fill=t["accent"],
            )

    def _loop(self):
        self._update()
        self._draw_frame()
        self.root.after(16, self._loop)


def main():
    root = tk.Tk()
    DinoGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
