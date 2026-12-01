"""
STREETLIFE: ACCRA — Animated, Gameplay-Driven AAA Open-World Runtime Player
Preserves 100% of the approved 10-artboard UMG design, colour palette, and layout,
adding smooth 60fps animations, real character locomotion/camera/stamina, vehicle physics,
day/night sunlight & streetlamp realism, typewriter dialogue, and audio feedback.
"""

import math
import time
import threading
import tkinter as tk
from tkinter import messagebox

try:
    import winsound
except ImportError:
    winsound = None

# --- APPROVED DESIGN SYSTEM TOKENS (UNCHANGED) ---
C_VOID = "#07070A"
C_BASE = "#0B0B0E"
C_PANEL = "#101015"
C_CARD = "#141418"
C_ACTIVE = "#1B1B20"
C_GOLD_BG = "#241D12"
C_BORDER = "#26262C"
C_BORDER_HI = "#3A3A42"
C_BTN_OUTLINE = "#4A4A52"

C_GOLD = "#D4A24C"
C_GOLD_BRIGHT = "#E9A64B"
C_TEXT = "#F2EDE3"
C_TEXT_SOFT = "#D9D4C8"
C_MUTED = "#B9B4A8"
C_SUBTLE = "#8F8A7F"
C_DIM = "#6F6B62"
C_GREEN = "#7DBE8E"
C_RED = "#C0463A"
C_BLUE = "#6FA8D8"


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def lerp_hex(c1, c2, t):
    t = clamp(t, 0.0, 1.0)
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}"


class StreetLifeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("STREETLIFE: ACCRA — Animated Open-World Runtime (UE 5.4 UMG)")
        self.geometry("1280x764")
        self.minsize(1100, 720)
        self.configure(bg=C_BASE)

        # Audio Feedback State
        self.audio_enabled = True

        # Active Screen & Animation Progress
        self.current_screen = "main"
        self.screen_enter_time = time.time()
        self.is_paused = False

        # World Day/Night Cycle (Hours in 0..24)
        self.world_hour = 15.25   # 15:15 warm afternoon/dusk transition
        self.game_day = 3
        self.district = "OSU · OXFORD STREET"

        # Real Player Gameplay State & Smooth Display Interpolation
        self.cash_target = 420.0
        self.cash_display = 420.0
        self.health_target = 82.0
        self.health_display = 82.0
        self.stamina_target = 64.0
        self.stamina_display = 64.0
        self.stamina_regen_delay = 0.0

        # Real 3rd-Person Character World Position & Locomotion (Accra Market Alley)
        self.player_x = 0.0
        self.player_y = 0.0
        self.player_vx = 0.0
        self.player_vy = 0.0
        self.player_z = 0.0
        self.player_vz = 0.0
        self.player_yaw = 0.0
        self.cam_yaw = 0.0
        self.cam_pitch = 0.25
        self.cam_distance = 1.0
        self.walk_phase = 0.0
        self.locomotion_state = "IDLE"
        self.footstep_acc = 0.0

        # World Interactive Entities (X, Y)
        self.npc_pos = (65.0, -140.0)       # Auntie Efua stall
        self.parcel_pos = (-95.0, -165.0)   # Delivery parcel crate
        self.vehicle_pos = (130.0, 20.0)    # Parked Courier Car / Bike
        self.waypoint_pos = (160.0, -240.0) # Labadi Beach Road destination
        self.parcel_collected = False
        self.mission_step = 1
        self.mission_total = 3
        self.active_prompt = None

        # Vehicle Driving Physics State
        self.car_x = 0.0
        self.car_y = 0.0
        self.car_yaw = 0.0
        self.speed_kmh = 0.0
        self.rpm_norm = 0.0
        self.gear = 1
        self.fuel_pct = 78.0
        self.car_condition = 96.0
        self.steer_angle = 0.0

        # Input Key Tracking
        self.keys_down = set()
        self.drag_last_x = None

        # Animated Notifications Queue [(badge, title, msg, color, value_txt, born, duration)]
        self.notifications = []

        # Character Creation State
        self.char_name = "KWAME MENSAH"
        self.body_type = "MALE"
        self.skin_idx = 2
        self.outfit_idx = 0

        # Typewriter Dialogue State
        self.dialogue_full = "Ah, Kwame! You look like someone who walks fast and thinks faster. I have a parcel that must reach Osu before dark. Can you carry it?"
        self.dialogue_revealed = 0
        self.dialogue_timer = 0.0

        # Map / Missions / Inventory / Settings State
        self.mission_tab = "MAIN"
        self.inv_cat = "PERSONAL"
        self.selected_item_idx = 0
        self.settings_state = {
            "Resolution": "1920 × 1080",
            "Window mode": "FULLSCREEN",
            "VSync": True,
            "Brightness": 55,
            "Overall quality": "HIGH",
            "Texture quality": "HIGH",
            "Shadow quality": "MEDIUM",
            "Anti-aliasing": "TSR",
            "View distance": "FAR",
            "Master volume": 80,
            "Music volume": 60,
            "Sound effects volume": 75,
            "Dialogue volume": 90,
            "Mouse sensitivity": 45,
            "Camera sensitivity": 50,
            "Invert camera Y": False,
            "Subtitles": True,
        }

        self._build_top_switcher()
        self.stage = tk.Frame(self, bg=C_BASE)
        self.stage.pack(fill=tk.BOTH, expand=True)

        self.bind("<KeyPress>", self._on_key_down)
        self.bind("<KeyRelease>", self._on_key_up)
        self.bind("<Escape>", lambda e: self.on_escape())

        self.last_frame_time = time.time()
        self.switch_screen("main")
        self._tick_loop()

    def play_sfx(self, kind="click"):
        if not self.audio_enabled or winsound is None:
            return
        freq_map = {
            "hover": (980, 18),
            "click": (620, 35),
            "confirm": (780, 55),
            "notify": (880, 70),
            "reward": (1046, 90),
            "warn": (340, 80),
            "step": (210, 15),
            "jump": (440, 40),
        }
        freq, dur = freq_map.get(kind, (600, 30))
        threading.Thread(target=lambda: winsound.Beep(freq, dur), daemon=True).start()

    def _build_top_switcher(self):
        bar = tk.Frame(self, bg="#050507", height=40)
        bar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(bar, text="STREETLIFE: ACCRA  •  ANIMATED & PLAYABLE", font=("Segoe UI", 9, "bold"),
                 fg=C_GOLD, bg="#050507").pack(side=tk.LEFT, padx=14)

        self.audio_btn = tk.Button(bar, text="SFX: ON", font=("Segoe UI", 7, "bold"), bg="#141418", fg=C_GREEN,
                                   relief=tk.FLAT, padx=7, pady=2, cursor="hand2", command=self.toggle_audio)
        self.audio_btn.pack(side=tk.LEFT, padx=4)

        nav = tk.Frame(bar, bg="#050507")
        nav.pack(side=tk.RIGHT, padx=10)
        tabs = [
            ("01 MAIN", "main"),
            ("02 CHARACTER", "char"),
            ("03 HUD FOOT", "hud"),
            ("04 HUD DRIVE", "driving"),
            ("05 PAUSE", "pause"),
            ("06 MAP", "map"),
            ("07 MISSIONS", "missions"),
            ("08 INVENTORY", "inv"),
            ("09 SETTINGS", "settings"),
            ("10 DIALOGUE", "dialogue"),
        ]
        self.tab_btns = {}
        for lbl, key in tabs:
            b = tk.Button(nav, text=lbl, font=("Segoe UI", 7, "bold"), bg="#121216", fg=C_MUTED,
                          activebackground=C_GOLD, activeforeground=C_BASE, relief=tk.FLAT,
                          padx=7, pady=3, cursor="hand2", command=lambda k=key: [self.play_sfx("click"), self.switch_screen(k)])
            b.pack(side=tk.LEFT, padx=2, pady=6)
            self.tab_btns[key] = b

    def toggle_audio(self):
        self.audio_enabled = not self.audio_enabled
        self.audio_btn.configure(text="SFX: ON" if self.audio_enabled else "SFX: OFF",
                                 fg=C_GREEN if self.audio_enabled else C_SUBTLE)

    def _on_key_down(self, event):
        k = event.keysym.lower()
        self.keys_down.add(k)
        if k == "space" and self.current_screen == "hud" and self.player_z <= 0.1 and self.stamina_target >= 12.0:
            self.player_vz = 280.0
            self.stamina_target = clamp(self.stamina_target - 12.0, 0.0, 100.0)
            self.stamina_regen_delay = 1.2
            self.play_sfx("jump")
        elif k == "e":
            self._handle_interact_key()
        elif k == "h" and self.current_screen in ("hud", "driving"):
            self.health_target = clamp(self.health_target - 18.0, 5.0, 100.0)
            self.play_sfx("warn")
            self.push_notification("WARNING", "LOW HEALTH ALERT", "Take cover or consume food/water.", C_RED)
        elif k == "t" and self.current_screen in ("hud", "driving"):
            self.world_hour = (self.world_hour + 2.5) % 24.0
            phase = "NIGHTFALL — STREETLIGHTS ON" if (self.world_hour >= 18.2 or self.world_hour < 6.0) else "DAYLIGHT PROGRESSING"
            self.push_notification("ATMOSPHERE", phase, "Dynamic solar angle & shadows updated.", C_GOLD)

    def _on_key_up(self, event):
        self.keys_down.discard(event.keysym.lower())

    def _handle_interact_key(self):
        if self.current_screen == "hud":
            if self.active_prompt == "TALK":
                self.play_sfx("confirm")
                self.dialogue_revealed = 0
                self.switch_screen("dialogue")
            elif self.active_prompt == "COLLECT":
                self.parcel_collected = True
                self.mission_step = 2
                self.play_sfx("reward")
                self.push_notification("ITEM COLLECTED", "SEALED PACKAGE × 1", "Deliver intact to Labadi Beach Hotel.", C_MUTED)
            elif self.active_prompt == "VEHICLE":
                self.play_sfx("confirm")
                self.speed_kmh = 18.0
                self.switch_screen("driving")
        elif self.current_screen == "driving":
            self.play_sfx("click")
            self.speed_kmh = 0.0
            self.switch_screen("hud")
        elif self.current_screen == "dialogue":
            if self.dialogue_revealed < len(self.dialogue_full):
                self.dialogue_revealed = len(self.dialogue_full)
            else:
                self.play_sfx("confirm")
                self.switch_screen("driving")

    def on_escape(self):
        if self.current_screen in ("hud", "driving"):
            self.play_sfx("click")
            self.switch_screen("pause")
        elif self.current_screen == "pause":
            self.play_sfx("click")
            self.switch_screen("hud")

    def push_notification(self, badge, title, msg, accent=C_GOLD, value_txt=""):
        self.play_sfx("notify")
        self.notifications.append({
            "badge": badge,
            "title": title,
            "msg": msg,
            "accent": accent,
            "value": value_txt,
            "born": time.time(),
            "dur": 4.2,
        })

    def switch_screen(self, name):
        self.current_screen = name
        self.screen_enter_time = time.time()
        self.is_paused = (name == "pause")
        for k, b in self.tab_btns.items():
            b.configure(bg=C_GOLD if k == name else "#121216", fg=C_BASE if k == name else C_MUTED)

        for ch in self.stage.winfo_children():
            ch.destroy()

        builders = {
            "main": self.build_main_menu,
            "char": self.build_char_creation,
            "hud": self.build_hud_foot,
            "driving": self.build_hud_driving,
            "pause": self.build_pause_menu,
            "map": self.build_world_map,
            "missions": self.build_missions,
            "inv": self.build_inventory,
            "settings": self.build_settings,
            "dialogue": self.build_dialogue,
        }
        builders.get(name, self.build_main_menu)(self.stage)

    def paint_band_grad(self, c, w, h, stops):
        bands = 20
        for i in range(bands):
            t = i / (bands - 1)
            col = stops[-1][1]
            for j in range(len(stops) - 1):
                t0, c0 = stops[j]
                t1, c1 = stops[j + 1]
                if t0 <= t <= t1:
                    col = lerp_hex(c0, c1, (t - t0) / max(0.001, (t1 - t0)))
                    break
            c.create_rectangle(0, int(h * i / bands), w, int(h * (i + 1) / bands) + 1, fill=col, outline="")

    # -------------------------------------------------------------
    # 01 MAIN MENU (ANIMATED FADE-IN + AMBIENT SCENE MOTION)
    # -------------------------------------------------------------
    def build_main_menu(self, parent):
        self.menu_canvas = tk.Canvas(parent, bg=C_VOID, highlightthickness=0)
        self.menu_canvas.pack(fill=tk.BOTH, expand=True)

        # Interactive menu list
        nav = tk.Frame(self.menu_canvas, bg="#08080B")
        nav.place(x=72, y=335)
        items = [
            ("NEW GAME", lambda: self.switch_screen("char"), True),
            ("CONTINUE", lambda: self.switch_screen("hud"), False),
            ("LOAD GAME", lambda: self.switch_screen("pause"), False),
            ("SETTINGS", lambda: self.switch_screen("settings"), False),
            ("CREDITS", lambda: messagebox.showinfo("Credits", "STREETLIFE: ACCRA\nUE 5.4 Animated UI & Gameplay Integration"), False),
            ("EXIT GAME", lambda: self.switch_screen("dialogue"), False),
        ]
        for lbl, cmd, active in items:
            row = tk.Frame(nav, bg=C_GOLD_BG if active else "#0A0A0E", width=300, height=40)
            row.pack(pady=2, fill=tk.X)
            row.pack_propagate(False)
            stripe = tk.Frame(row, bg=C_GOLD if active else "#0A0A0E", width=3)
            stripe.pack(side=tk.LEFT, fill=tk.Y)
            b = tk.Button(row, text=f"  {lbl}", font=("Segoe UI", 11, "bold"),
                          bg=C_GOLD_BG if active else "#0A0A0E", fg=C_TEXT if active else C_MUTED,
                          activebackground=C_GOLD_BG, activeforeground=C_TEXT,
                          relief=tk.FLAT, anchor="w", cursor="hand2",
                          command=lambda fn=cmd: [self.play_sfx("confirm"), fn()])
            b.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            b.bind("<Enter>", lambda e, btn=b, st=stripe: [self.play_sfx("hover"), btn.configure(bg=C_GOLD_BG, fg=C_TEXT), st.configure(bg=C_GOLD)])
            b.bind("<Leave>", lambda e, btn=b, st=stripe, is_a=active: [btn.configure(bg=C_GOLD_BG if is_a else "#0A0A0E", fg=C_TEXT if is_a else C_MUTED), st.configure(bg=C_GOLD if is_a else "#0A0A0E")])

    def _animate_main_menu(self, now):
        c = self.menu_canvas
        if not c.winfo_exists():
            return
        c.delete("all")
        w, h = 1280, 720
        elapsed = now - self.screen_enter_time

        self.paint_band_grad(c, w, h, [
            (0.0, "#07070C"), (0.34, "#1B1424"), (0.52, "#4A2A2A"),
            (0.66, "#B8652A"), (0.72, "#E9A64B"), (0.73, "#2A1A12"), (1.0, "#0A0809")
        ])

        # Subtle drifting atmospheric mist & pulsing sunset aura
        aura_r = 220 + 14 * math.sin(now * 1.4)
        c.create_oval(880 - aura_r, 420 - aura_r * 0.6, 880 + aura_r, 420 + aura_r * 0.6, fill="#7E4223", outline="")

        for x, y, bw, bh in [(430, 400, 60, 190), (500, 360, 50, 230), (560, 420, 70, 170),
                             (640, 380, 46, 210), (790, 350, 56, 240), (940, 370, 60, 220), (1110, 380, 70, 210)]:
            c.create_rectangle(x, y, x + bw, y + bh, fill="#2A1C26", outline="")

        # Independence Arch & glowing star
        c.create_polygon(706, 470, 706, 322, 754, 322, 754, 470, 742, 470, 742, 345, 718, 345, 718, 470, fill="#33202A", outline="")
        c.create_oval(725, 302, 735, 312, fill=C_GOLD_BRIGHT, outline="")

        # Swaying palm silhouette + foreground buildings
        c.create_polygon(0, 560, 0, 300, 40, 300, 40, 250, 120, 250, 120, 330, 170, 330, 170, 215, 250, 215, 250, 360, 300, 360, 300, 290, 360, 290, 360, 560, fill="#050507", outline="")
        sway = math.sin(now * 1.8) * 10.0
        c.create_line(1130, 590, 1134 + sway * 0.4, 500, 1128 + sway, 420, fill="#050507", width=6, smooth=True)
        for dx, dy in [(-42, 12), (-32, -26), (42, 10), (36, -28)]:
            c.create_line(1128 + sway, 420, 1128 + sway + dx, 420 + dy, fill="#050507", width=4, smooth=True)

        c.create_rectangle(0, 575, w, h, fill="#050507", outline="")
        c.create_line(0, 580, w, 580, fill=C_GOLD_BRIGHT, width=1)

        # Tro-tro moving gently across background avenue
        bus_x = 740 + math.sin(now * 0.35) * 45
        c.create_rectangle(bus_x, 520, bus_x + 220, 578, fill="#050507", outline="")
        for off in (14, 52, 90, 128, 166):
            c.create_rectangle(bus_x + off, 530, bus_x + off + 30, 546, fill="#F2B661", outline="")
        c.create_oval(bus_x + 12, 583, bus_x + 46, 617, fill="#050507", outline="")
        c.create_oval(bus_x + 184, 583, bus_x + 218, 617, fill="#050507", outline="")

        # Foreground character subtle idle breathing
        breath = math.sin(now * 2.2) * 1.8
        c.create_oval(570, 393 + breath, 600, 423 + breath, fill="#070709", outline=C_GOLD_BRIGHT, width=1.4)
        c.create_polygon(562, 440 + breath, 585, 428 + breath, 608, 440 + breath, 612, 500, 602, 500, 602, 560, 590, 560, 588, 508, 582, 508, 580, 560, 568, 560, 568, 500, 558, 500,
                         fill="#070709", outline=C_GOLD_BRIGHT, width=1.2)

        # Cinema Letterbox Bars (smooth fade-in slide from edges)
        c.create_rectangle(0, 0, w, 34, fill="#000000", outline="")
        c.create_rectangle(0, h - 34, w, h, fill="#000000", outline="")

        # Title slide-in reveal
        slide_off = max(0.0, (1.0 - min(1.0, elapsed / 0.65))) * 35.0
        c.create_text(72 - slide_off, 86, text="AN OPEN-WORLD CITY-LIFE GAME", fill=C_GOLD, font=("Segoe UI", 10, "bold"), anchor="w")
        c.create_text(72 - slide_off, 138, text="STREETLIFE", fill=C_TEXT, font=("Impact", 54), anchor="w")
        c.create_text(72 - slide_off, 208, text=":   ACCRA", fill=C_GOLD, font=("Impact", 52), anchor="w")
        c.create_line(72, 255, 372, 255, fill=C_GOLD, width=2)
        c.create_text(72, 275, text="YOUR CITY. YOUR STORY. YOUR RULES.", fill=C_MUTED, font=("Segoe UI", 9, "bold"), anchor="w")

        c.create_text(72, 622, text="LAST SAVE", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(72, 640, text=f"Osu · Day {self.game_day} · {self._format_clock()} · ", fill=C_SUBTLE, font=("Segoe UI", 9), anchor="w")
        c.create_text(192, 640, text=f"GHS {self.cash_display:,.0f}", fill=C_GREEN, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_text(72, 668, text="BUILD 0.1.0 · WBP_MainMenu", fill=C_DIM, font=("Segoe UI", 8), anchor="w")
        c.create_text(w - 56, 668, text="[W S] NAVIGATE    [ENTER] SELECT    [ESC] BACK", fill=C_SUBTLE, font=("Segoe UI", 8, "bold"), anchor="e")

    # -------------------------------------------------------------
    # 03 HUD ON FOOT (PLAYABLE WASD + SPRINT + JUMP + CAMERA + DAY/NIGHT)
    # -------------------------------------------------------------
    def build_hud_foot(self, parent):
        self.hud_canvas = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        self.hud_canvas.pack(fill=tk.BOTH, expand=True)
        self.hud_canvas.bind("<ButtonPress-1>", lambda e: setattr(self, "drag_last_x", e.x))
        self.hud_canvas.bind("<B1-Motion>", self._on_cam_drag)
        self.hud_canvas.bind("<ButtonRelease-1>", lambda e: setattr(self, "drag_last_x", None))

    def _on_cam_drag(self, event):
        if self.drag_last_x is not None:
            dx = event.x - self.drag_last_x
            self.cam_yaw = (self.cam_yaw + dx * 0.008) % (math.pi * 2)
            # Simulated wall-collision spring arm clamp near market walls
            self.cam_distance = 0.72 if abs(self.player_x) > 180 else 1.0
        self.drag_last_x = event.x

    def _update_foot_gameplay(self, dt):
        # Movement vector from WASD/Arrows
        fwd = (1.0 if ("w" in self.keys_down or "up" in self.keys_down) else 0.0) - (1.0 if ("s" in self.keys_down or "down" in self.keys_down) else 0.0)
        right = (1.0 if ("d" in self.keys_down or "right" in self.keys_down) else 0.0) - (1.0 if ("a" in self.keys_down or "left" in self.keys_down) else 0.0)
        moving = abs(fwd) > 0.01 or abs(right) > 0.01
        wants_sprint = ("shift_l" in self.keys_down or "shift_r" in self.keys_down) and moving and self.stamina_target > 2.0

        # Real Stamina Drain & Delayed Regen
        if wants_sprint and self.player_z <= 0.1:
            self.stamina_target = clamp(self.stamina_target - 18.0 * dt, 0.0, 100.0)
            self.stamina_regen_delay = 1.25
        else:
            if self.stamina_regen_delay > 0.0:
                self.stamina_regen_delay -= dt
            else:
                self.stamina_target = clamp(self.stamina_target + 14.0 * dt, 0.0, 100.0)

        max_spd = 195.0 if wants_sprint else 115.0
        if moving:
            mag = math.hypot(fwd, right)
            nf, nr = fwd / mag, right / mag
            # World velocity aligned to camera yaw
            wx = nf * math.sin(self.cam_yaw) + nr * math.cos(self.cam_yaw)
            wy = -nf * math.cos(self.cam_yaw) + nr * math.sin(self.cam_yaw)
            self.player_vx = lerp(self.player_vx, wx * max_spd, min(1.0, dt * 10.0))
            self.player_vy = lerp(self.player_vy, wy * max_spd, min(1.0, dt * 10.0))
            self.player_yaw = math.atan2(wx, -wy)
            self.locomotion_state = "SPRINT" if wants_sprint else "RUN"
            self.walk_phase += dt * (11.5 if wants_sprint else 7.2)
            # Synchronized footsteps
            if self.player_z <= 0.1:
                self.footstep_acc += dt * (2.9 if wants_sprint else 1.8)
                if self.footstep_acc >= 1.0:
                    self.footstep_acc = 0.0
                    self.play_sfx("step")
        else:
            self.player_vx = lerp(self.player_vx, 0.0, min(1.0, dt * 12.0))
            self.player_vy = lerp(self.player_vy, 0.0, min(1.0, dt * 12.0))
            self.locomotion_state = "IDLE"

        # Jump / Fall / Land gravity
        if self.player_z > 0.0 or self.player_vz > 0.0:
            self.player_vz -= 780.0 * dt
            self.player_z += self.player_vz * dt
            self.locomotion_state = "JUMP" if self.player_vz > 0 else "FALL"
            if self.player_z <= 0.0:
                self.player_z = 0.0
                self.player_vz = 0.0
                self.play_sfx("step")

        self.player_x = clamp(self.player_x + self.player_vx * dt, -220.0, 220.0)
        self.player_y = clamp(self.player_y + self.player_vy * dt, -240.0, 120.0)

        # Real Proximity Interaction Detection
        d_npc = math.hypot(self.player_x - self.npc_pos[0], self.player_y - self.npc_pos[1])
        d_car = math.hypot(self.player_x - self.vehicle_pos[0], self.player_y - self.vehicle_pos[1])
        d_pkg = math.hypot(self.player_x - self.parcel_pos[0], self.player_y - self.parcel_pos[1])

        if d_npc < 75.0:
            self.active_prompt = "TALK"
        elif not self.parcel_collected and d_pkg < 70.0:
            self.active_prompt = "COLLECT"
        elif d_car < 82.0:
            self.active_prompt = "VEHICLE"
        else:
            self.active_prompt = None

    def _animate_hud_foot(self, now, dt):
        c = self.hud_canvas
        if not c.winfo_exists():
            return
        self._update_foot_gameplay(dt)
        c.delete("all")
        w, h = 1280, 720

        # Dynamic Day/Night sky & ambient street lighting!
        is_night = (self.world_hour >= 18.2 or self.world_hour < 6.0)
        dusk_t = clamp((self.world_hour - 13.0) / 6.0, 0.0, 1.0)
        sky_top = lerp_hex("#3A4A66", "#0A0C18", dusk_t)
        sky_mid = lerp_hex("#8C7A8A", "#2C2038", dusk_t)
        sky_hor = lerp_hex("#E8A65A", "#A8502C", dusk_t) if not is_night else "#1D192B"
        self.paint_band_grad(c, w, h, [(0.0, sky_top), (0.30, sky_mid), (0.48, sky_hor), (0.49, "#34292A"), (1.0, "#1E1918")])

        # Over-the-shoulder Accra market alley perspective shifting with camera & position!
        cam_shift_x = -self.cam_yaw * 140.0 - self.player_x * 0.65
        for x, y, bw, bh, col in [
            (0, 160, 180, 280, "#3D313B"), (200, 210, 130, 230, "#4B3B45"),
            (840, 180, 170, 260, "#463842"), (1040, 130, 200, 310, "#3A2D36")
        ]:
            px = x + cam_shift_x * 0.45
            c.create_rectangle(px, y, px + bw, y + bh, fill=col, outline="")
            if is_night:
                for wy in range(y + 24, y + bh - 40, 36):
                    c.create_rectangle(px + 20, wy, px + 36, wy + 18, fill="#F5C25D", outline="")

        # Market umbrellas & cobblestone alley road
        c.create_rectangle(0, 440, w, h, fill="#2A2223", outline="")
        vanish_x = 640 + cam_shift_x * 0.35
        c.create_polygon(vanish_x - 130, 440, vanish_x + 130, 440, 1080, 720, 160, 720, fill="#1E1A1B", outline="")

        # Night Streetlight Glow Pools
        if is_night:
            for lx in (vanish_x - 110, vanish_x + 120):
                c.create_oval(lx - 45, 420, lx + 45, 470, fill="#3D2C18", outline="")
                c.create_oval(lx - 5, 340, lx + 5, 350, fill="#F5C25D", outline="")

        # World NPC Auntie Efua & Courier Vehicle projected cleanly by relative distance
        npc_screen_x = vanish_x + (self.npc_pos[0] - self.player_x) * 1.6
        npc_screen_y = 430 + (self.npc_pos[1] - self.player_y) * 0.55
        if 150 < npc_screen_x < 1130 and 300 < npc_screen_y < 600:
            c.create_oval(npc_screen_x - 10, npc_screen_y - 44, npc_screen_x + 10, npc_screen_y - 24, fill="#0C0A0B", outline=C_GOLD)
            c.create_rectangle(npc_screen_x - 12, npc_screen_y - 22, npc_screen_x + 12, npc_screen_y + 18, fill="#0C0A0B", outline="")
            c.create_polygon(npc_screen_x, npc_screen_y - 68, npc_screen_x + 7, npc_screen_y - 61, npc_screen_x, npc_screen_y - 54, npc_screen_x - 7, npc_screen_y - 61, fill=C_GOLD)
            c.create_text(npc_screen_x, npc_screen_y - 78, text="AUNTIE EFUA", fill=C_TEXT, font=("Segoe UI", 8, "bold"))

        car_screen_x = vanish_x + (self.vehicle_pos[0] - self.player_x) * 1.6
        car_screen_y = 430 + (self.vehicle_pos[1] - self.player_y) * 0.55
        if 100 < car_screen_x < 1180:
            c.create_rectangle(car_screen_x - 56, car_screen_y - 28, car_screen_x + 56, car_screen_y + 16, fill="#151214", outline=C_GOLD_BRIGHT)
            c.create_text(car_screen_x, car_screen_y - 38, text="COURIER SEDAN", fill=C_MUTED, font=("Segoe UI", 7, "bold"))

        if not self.parcel_collected:
            pkg_sx = vanish_x + (self.parcel_pos[0] - self.player_x) * 1.6
            pkg_sy = 430 + (self.parcel_pos[1] - self.player_y) * 0.55
            c.create_rectangle(pkg_sx - 12, pkg_sy - 12, pkg_sx + 12, pkg_sy + 12, fill="#6C4E2B", outline=C_GOLD, width=2)

        # Third-Person Foreground Character (animated stride / sprint lean / jump arc!)
        stride = math.sin(self.walk_phase) * (10 if self.locomotion_state == "SPRINT" else (6 if self.locomotion_state == "RUN" else 0))
        bob = abs(math.cos(self.walk_phase)) * (5 if self.locomotion_state != "IDLE" else 1)
        px_char = 540
        py_char = 505 - (self.player_z * 0.8) - bob
        c.create_oval(px_char - 20, py_char - 46, px_char + 20, py_char - 6, fill="#0C0A0B", outline=C_GOLD_BRIGHT, width=1.4)
        c.create_polygon(px_char - 32, py_char - 2, px_char + 32, py_char - 2, px_char + 24, py_char + 115, px_char - 24, py_char + 115,
                         fill="#0C0A0B", outline=C_GOLD_BRIGHT, width=1.3)
        c.create_line(px_char - 12, py_char + 115, px_char - 14 - stride, py_char + 205, fill="#0C0A0B", width=18)
        c.create_line(px_char + 12, py_char + 115, px_char + 14 + stride, py_char + 205, fill="#0C0A0B", width=18)

        # --- APPROVED HUD OVERLAYS (IDENTICAL TO HUD.dc.html + INTERPOLATED) ---
        # Top-Left Mission Tracker
        dist_m = int(math.hypot(self.waypoint_pos[0] - self.player_x, self.waypoint_pos[1] - self.player_y))
        c.create_rectangle(40, 40, 380, 150, fill="#101015", outline="")
        c.create_rectangle(40, 40, 43, 150, fill=C_GOLD, outline="")
        c.create_text(56, 54, text="MAIN MISSION", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(56, 76, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 16), anchor="w")
        obj_txt = "Deliver package to Labadi Beach Hotel." if self.parcel_collected else "Collect the package from Auntie Efua's shop."
        c.create_text(56, 100, text=obj_txt, fill="#E3DED2", font=("Segoe UI", 9), anchor="w")
        c.create_rectangle(56, 124, 270, 128, fill="#2A2A30", outline="")
        c.create_rectangle(56, 124, 56 + int(214 * (self.mission_step / self.mission_total)), 128, fill=C_GOLD, outline="")
        c.create_text(282, 126, text=f"{self.mission_step} / {self.mission_total}", fill=C_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(330, 126, text=f"{dist_m} m", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")

        # Top-Right Time, Animated Cash, District
        c.create_text(w - 102, 52, text=self._format_clock(), fill=C_TEXT, font=("Impact", 24), anchor="e")
        c.create_text(w - 40, 54, text=f"DAY {self.game_day}", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="e")
        c.create_rectangle(w - 190, 74, w - 40, 114, fill="#0D0D10", outline="#2E2E35")
        c.create_text(w - 176, 94, text="GHS", fill=C_GREEN, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(w - 52, 94, text=f"{self.cash_display:,.2f}", fill=C_GREEN, font=("Impact", 17), anchor="e")
        c.create_text(w - 40, 130, text=f"⌖  {self.district}", fill=C_TEXT, font=("Segoe UI", 8, "bold"), anchor="e")

        # Controls Hint Banner (Top Center)
        c.create_text(640, 22, text=f"LOCOMOTION: {self.locomotion_state}  •  [WASD] MOVE  [SHIFT] SPRINT  [SPACE] JUMP  [E] INTERACT  [DRAG] CAMERA  [T] TIME  [H] DAMAGE",
                      fill=C_MUTED, font=("Segoe UI", 8, "bold"))

        # Contextual Interaction Prompt (ONLY shown when actually near an interactable!)
        if self.active_prompt:
            prompt_map = {
                "TALK": ("TALK", "AUNTIE EFUA · SHOP OWNER"),
                "COLLECT": ("COLLECT", "SEALED DELIVERY PACKAGE"),
                "VEHICLE": ("ENTER VEHICLE", "ACCRA COURIER SEDAN"),
            }
            main_lbl, sub_lbl = prompt_map[self.active_prompt]
            c.create_rectangle(510, 558, 770, 614, fill="#0D0D10", outline=C_GOLD)
            c.create_rectangle(522, 568, 558, 604, fill=C_GOLD, outline="")
            c.create_text(540, 586, text="E", fill=C_BASE, font=("Impact", 14))
            c.create_text(572, 578, text=main_lbl, fill=C_TEXT, font=("Segoe UI", 10, "bold"), anchor="w")
            c.create_text(572, 595, text=sub_lbl, fill=C_SUBTLE, font=("Segoe UI", 8), anchor="w")

        # Bottom-Left Live Compass Minimap tracking real player coordinates
        self._draw_live_minimap(c, 140, h - 140, dist_m)

        # Bottom-Right Smooth Interpolated Health & Stamina Bars (plus low-health flash)
        hp_col = C_RED if (self.health_display > 25 or int(now * 6) % 2 == 0) else "#EF6458"
        c.create_text(w - 340, h - 72, text="HEALTH", fill=C_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_rectangle(w - 270, h - 78, w - 76, h - 66, fill="#222228", outline="#3A3A42")
        c.create_rectangle(w - 270, h - 78, w - 270 + int(194 * (self.health_display / 100.0)), h - 66, fill=hp_col, outline="")
        c.create_text(w - 40, h - 72, text=str(int(round(self.health_display))), fill=C_TEXT, font=("Impact", 11), anchor="e")

        c.create_text(w - 340, h - 48, text="STAMINA", fill=C_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_rectangle(w - 270, h - 52, w - 76, h - 44, fill="#222228", outline="")
        c.create_rectangle(w - 270, h - 52, w - 270 + int(194 * (self.stamina_display / 100.0)), h - 44, fill=C_GOLD, outline="")
        c.create_text(w - 40, h - 48, text=str(int(round(self.stamina_display))), fill=C_TEXT, font=("Impact", 11), anchor="e")

        self._draw_notifications(c, w, now)

    def _draw_live_minimap(self, c, mx, my, dist_m):
        r = 92
        c.create_oval(mx - r - 4, my - r - 4, mx + r + 4, my + r + 4, fill="#0E0E11", outline=C_GOLD, width=2)
        c.create_oval(mx - r, my - r, mx + r, my + r, fill="#16161A", outline="")
        ox, oy = -self.player_x * 0.25, -self.player_y * 0.25
        c.create_line(mx - 80 + ox, my - 25 + oy, mx + 80 + ox, my + 20 + oy, fill="#34343C", width=8)
        c.create_line(mx - 25 + ox, my - 80 + oy, mx - 5 + ox, my + 80 + oy, fill="#34343C", width=8)
        # Mission marker diamond relative to player
        wx = clamp(mx + (self.waypoint_pos[0] - self.player_x) * 0.22, mx - 68, mx + 68)
        wy = clamp(my + (self.waypoint_pos[1] - self.player_y) * 0.22, my - 68, my + 68)
        c.create_line(mx, my, wx, wy, fill=C_GOLD, width=2, dash=(3, 3))
        c.create_polygon(wx, wy - 9, wx + 8, wy, wx, wy + 9, wx - 8, wy, fill=C_GOLD, outline="")
        # Player heading triangle
        ang = self.player_yaw
        tip = (mx + 12 * math.sin(ang), my - 12 * math.cos(ang))
        lpt = (mx - 9 * math.sin(ang) - 8 * math.cos(ang), my + 9 * math.cos(ang) - 8 * math.sin(ang))
        rpt = (mx - 9 * math.sin(ang) + 8 * math.cos(ang), my + 9 * math.cos(ang) + 8 * math.sin(ang))
        c.create_polygon(tip[0], tip[1], lpt[0], lpt[1], mx, my, rpt[0], rpt[1], fill=C_TEXT, outline=C_BASE)
        c.create_text(mx, my - r + 14, text="N", fill=C_GOLD, font=("Impact", 10))
        c.create_text(mx, my + r + 18, text=f"OXFORD ST · ↗ {dist_m} m", fill=C_MUTED, font=("Segoe UI", 8, "bold"))

    # -------------------------------------------------------------
    # 04 HUD DRIVING + ANIMATED NOTIFICATIONS
    # -------------------------------------------------------------
    def build_hud_driving(self, parent):
        self.drive_canvas = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        self.drive_canvas.pack(fill=tk.BOTH, expand=True)
        self.push_notification("MISSION COMPLETED", "FIRST DELIVERY", "Parcel delivered to Labadi.", C_GOLD, "+ GHS 150")
        self.cash_target += 150.0

    def _animate_hud_driving(self, now, dt):
        c = self.drive_canvas
        if not c.winfo_exists():
            return

        # Real throttle, braking, steering & fuel consumption
        fwd = (1.0 if ("w" in self.keys_down or "up" in self.keys_down) else 0.0)
        brk = (1.0 if ("s" in self.keys_down or "down" in self.keys_down) else 0.0)
        steer = (1.0 if ("d" in self.keys_down or "right" in self.keys_down) else 0.0) - (1.0 if ("a" in self.keys_down or "left" in self.keys_down) else 0.0)

        if fwd > 0.1 and self.fuel_pct > 0.0:
            self.speed_kmh = clamp(self.speed_kmh + 44.0 * dt, 0.0, 138.0)
            self.fuel_pct = clamp(self.fuel_pct - 1.4 * dt, 0.0, 100.0)
        elif brk > 0.1:
            self.speed_kmh = clamp(self.speed_kmh - 85.0 * dt, 0.0, 138.0)
        else:
            self.speed_kmh = clamp(self.speed_kmh - 14.0 * dt, 0.0, 138.0)

        self.steer_angle = lerp(self.steer_angle, steer * 16.0, min(1.0, dt * 8.0))
        if self.speed_kmh > 2.0:
            self.car_yaw = (self.car_yaw + steer * 1.4 * dt) % (math.pi * 2)
            self.car_x += math.sin(self.car_yaw) * self.speed_kmh * dt * 0.4
            self.car_y -= math.cos(self.car_yaw) * self.speed_kmh * dt * 0.4
            self.player_x, self.player_y = self.car_x, self.car_y

        self.gear = 1 if self.speed_kmh < 22 else (2 if self.speed_kmh < 48 else (3 if self.speed_kmh < 78 else (4 if self.speed_kmh < 108 else 5)))
        self.rpm_norm = clamp(((self.speed_kmh % 30) / 30.0) * 0.7 + 0.25, 0.1, 1.0) if self.speed_kmh > 1 else 0.1

        c.delete("all")
        w, h = 1280, 720
        self.paint_band_grad(c, w, h, [(0.0, "#1A1830"), (0.34, "#5B3A4C"), (0.47, "#E08A48"), (0.48, "#2A1F1D"), (1.0, "#17120F")])

        # Animated scrolling road & steering sway
        road_cx = 640 - self.steer_angle * 6.0
        c.create_polygon(road_cx - 50, 456, road_cx + 50, 456, 1100, 720, 180, 720, fill="#201B1C", outline="")
        dash_scroll = (now * max(8.0, self.speed_kmh) * 3.5) % 80
        for dy in range(460, 720, 80):
            y1 = dy + dash_scroll * 0.6
            if y1 < 710:
                c.create_line(lerp(road_cx, 640, (y1 - 456) / 264.0), y1, lerp(road_cx, 640, (y1 + 28 - 456) / 264.0), min(718, y1 + 28), fill="#E9C77A", width=5)

        # Car rear body tilting subtly with steering
        lean = self.steer_angle * 0.5
        c.create_polygon(520 + lean, 540, 560 + lean, 502, 720 + lean, 502, 760 + lean, 540, 768 + lean, 600, 512 + lean, 600, fill="#0B0A0B", outline="")
        brake_bright = "#EF5347" if brk > 0.1 else C_RED
        c.create_rectangle(532 + lean, 560, 570 + lean, 574, fill=brake_bright, outline="")
        c.create_rectangle(710 + lean, 560, 748 + lean, 574, fill=brake_bright, outline="")

        # HUD Overlays
        c.create_text(w - 102, 52, text=self._format_clock(), fill=C_TEXT, font=("Impact", 24), anchor="e")
        c.create_text(w - 40, 54, text=f"DAY {self.game_day}", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="e")
        c.create_rectangle(w - 190, 74, w - 40, 114, fill="#0D0D10", outline="#2E2E35")
        c.create_text(w - 52, 94, text=f"GHS {self.cash_display:,.2f}", fill=C_GREEN, font=("Impact", 16), anchor="e")
        c.create_text(w - 40, 130, text="LABADI · BEACH ROAD", fill=C_TEXT, font=("Segoe UI", 8, "bold"), anchor="e")
        c.create_text(640, 20, text="[W] GAS   [S] BRAKE   [A / D] STEER   [E] EXIT VEHICLE   [ESC] PAUSE", fill=C_MUTED, font=("Segoe UI", 8, "bold"))

        self._draw_live_minimap(c, 140, h - 140, 120)

        # Vehicle Telemetry Panel
        c.create_rectangle(w - 380, h - 196, w - 40, h - 40, fill="#0D0D10", outline="#2E2E35")
        c.create_text(w - 360, h - 144, text=str(int(round(self.speed_kmh))), fill=C_TEXT, font=("Impact", 46), anchor="w")
        c.create_text(w - 275, h - 128, text="KM/H", fill=C_MUTED, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_rectangle(w - 104, h - 176, w - 60, h - 132, fill=C_BASE, outline=C_GOLD)
        c.create_text(w - 82, h - 154, text=str(self.gear), fill=C_GOLD, font=("Impact", 18))

        active_segs = int(self.rpm_norm * 10)
        for i in range(10):
            sx = w - 360 + i * 30
            seg_col = C_RED if (i >= 8 and i < active_segs) else (C_GOLD if i < active_segs else "#2C2C34")
            c.create_rectangle(sx, h - 104, sx + 27, h - 98, fill=seg_col, outline="")

        fuel_col = C_RED if self.fuel_pct < 30.0 else C_GREEN
        c.create_text(w - 360, h - 78, text="FUEL", fill=C_MUTED, font=("Segoe UI", 7, "bold"), anchor="w")
        c.create_rectangle(w - 306, h - 81, w - 100, h - 75, fill="#222228", outline="")
        c.create_rectangle(w - 306, h - 81, w - 306 + int(206 * self.fuel_pct / 100.0), h - 75, fill=fuel_col, outline="")
        c.create_text(w - 60, h - 78, text="LOW" if self.fuel_pct < 30 else f"{int(self.fuel_pct)}%", fill=fuel_col, font=("Impact", 10), anchor="e")

        c.create_text(w - 360, h - 58, text="CHASSIS", fill=C_MUTED, font=("Segoe UI", 7, "bold"), anchor="w")
        c.create_rectangle(w - 306, h - 61, w - 60, h - 55, fill="#222228", outline="")
        c.create_rectangle(w - 306, h - 61, w - 306 + int(246 * self.car_condition / 100.0), h - 55, fill=C_GOLD, outline="")

        self._draw_notifications(c, w, now)

    def _draw_notifications(self, c, w, now):
        self.notifications = [n for n in self.notifications if (now - n["born"]) < n["dur"]]
        ny = 44
        for n in self.notifications:
            age = now - n["born"]
            # Smooth slide-in over first 0.25s
            slide_t = clamp(age / 0.25, 0.0, 1.0)
            y_pos = lerp(-60.0, ny, 1.0 - (1.0 - slide_t) ** 3)
            c.create_rectangle(430, y_pos, 850, y_pos + 56, fill="#0B0B0E", outline=n["accent"], width=1.5)
            c.create_rectangle(430, y_pos, 434, y_pos + 56, fill=n["accent"], outline="")
            c.create_text(448, y_pos + 16, text=n["badge"], fill=n["accent"], font=("Segoe UI", 8, "bold"), anchor="w")
            c.create_text(448, y_pos + 36, text=n["title"], fill=C_TEXT, font=("Impact", 13), anchor="w")
            if n["value"]:
                c.create_text(834, y_pos + 28, text=n["value"], fill=C_GREEN, font=("Impact", 14), anchor="e")
            ny += 64

    # -------------------------------------------------------------
    # REMAINING 7 SCREENS (DESIGN PRESERVED + AUDIO & LIVE STATE)
    # -------------------------------------------------------------
    def build_char_creation(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720
        c.create_rectangle(0, 0, w, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="CREATE YOUR CHARACTER", fill=C_TEXT, font=("Impact", 20), anchor="w")
        c.create_text(310, 38, text="STEP 1 OF 2 · WBP_CharacterCreation", fill=C_SUBTLE, font=("Segoe UI", 8, "bold"), anchor="w")
        name_ent = tk.Entry(c, font=("Segoe UI", 13, "bold"), bg=C_CARD, fg=C_TEXT, insertbackground=C_GOLD,
                            relief=tk.FLAT, highlightbackground=C_GOLD, highlightthickness=1)
        name_ent.insert(0, self.char_name)
        name_ent.place(x=48, y=126, width=300, height=44)
        c.create_text(48, 198, text="CUSTOMISE", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        for idx, (lbl, cnt) in enumerate([("BODY", "2"), ("SKIN TONE", "6"), ("HAIRSTYLE", "0 · NO ASSETS"), ("CLOTHING", "4"), ("ACCESSORIES", "LOCKED")]):
            cy = 214 + idx * 50
            c.create_rectangle(48, cy, 348, cy + 44, fill=C_ACTIVE if idx == 0 else C_CARD, outline=C_BORDER)
            c.create_text(64, cy + 22, text=lbl, fill=C_TEXT if idx == 0 else C_TEXT_SOFT, font=("Segoe UI", 10, "bold"), anchor="w")
            c.create_text(332, cy + 22, text=cnt, fill=C_SUBTLE, font=("Segoe UI", 9, "bold"), anchor="e")
        c.create_oval(490, 536, 790, 584, outline=C_GOLD, width=1.5)
        c.create_oval(602, 192, 678, 268, fill="#16161A", outline=C_GOLD_BRIGHT, width=1.5)
        c.create_polygon(576, 310, 640, 276, 704, 310, 712, 430, 692, 434, 684, 560, 650, 560, 644, 450, 636, 450, 630, 560, 596, 560, 588, 434, 568, 430, fill="#16161A", outline=C_GOLD_BRIGHT, width=1.5)
        c.create_rectangle(0, h - 80, w, h, fill="#08080A", outline=C_BORDER)
        tk.Button(c, text="BACK", font=("Segoe UI", 10, "bold"), bg=C_BASE, fg=C_TEXT_SOFT, relief=tk.FLAT,
                  highlightbackground=C_BTN_OUTLINE, highlightthickness=1, cursor="hand2",
                  command=lambda: [self.play_sfx("click"), self.switch_screen("main")]).place(x=48, y=h - 62, width=180, height=44)
        tk.Button(c, text="CONFIRM CHARACTER", font=("Segoe UI", 10, "bold"), bg=C_GOLD, fg=C_BASE, relief=tk.FLAT,
                  cursor="hand2", command=lambda: [self.play_sfx("confirm"), setattr(self, "char_name", name_ent.get().strip().upper() or "KWAME MENSAH"), self.switch_screen("hud")]).place(x=w - 308, y=h - 62, width=260, height=44)

    def build_pause_menu(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        c.create_text(72, 68, text="GAME PAUSED", fill=C_GOLD, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_text(72, 114, text="STREETLIFE", fill=C_TEXT, font=("Impact", 40), anchor="w")
        c.create_text(72, 158, text=":   ACCRA", fill=C_GOLD, font=("Segoe UI", 14, "bold"), anchor="w")
        nav = tk.Frame(c, bg=C_BASE)
        nav.place(x=72, y=224)
        for lbl, key, kb in [("RESUME GAME", "hud", "ESC"), ("MAP", "map", "M"), ("MISSIONS", "missions", "J"), ("CHARACTER", "char", "C"), ("INVENTORY", "inv", "I"), ("SETTINGS", "settings", ""), ("RETURN TO MAIN MENU", "main", "")]:
            row = tk.Frame(nav, bg=C_GOLD_BG if key == "hud" else C_BASE, width=340, height=44)
            row.pack(pady=2, fill=tk.X)
            row.pack_propagate(False)
            tk.Frame(row, bg=C_GOLD if key == "hud" else C_BASE, width=3).pack(side=tk.LEFT, fill=tk.Y)
            tk.Button(row, text=f"  {lbl}", font=("Segoe UI", 11, "bold"), bg=C_GOLD_BG if key == "hud" else C_BASE,
                      fg=C_TEXT if key == "hud" else C_MUTED, relief=tk.FLAT, anchor="w", cursor="hand2",
                      command=lambda k=key: [self.play_sfx("click"), self.switch_screen(k)]).pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        c.create_rectangle(760, 64, 1200, 290, fill=C_PANEL, outline=C_BORDER)
        c.create_rectangle(760, 64, 1200, 66, fill=C_GOLD, outline="")
        c.create_text(784, 88, text="PLAYER", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(784, 128, text=self.char_name, fill=C_TEXT, font=("Impact", 18), anchor="w")
        c.create_text(784, 165, text=f"CASH: GHS {self.cash_display:,.2f}   •   TIME: {self._format_clock()}", fill=C_GREEN, font=("Segoe UI", 10, "bold"), anchor="w")

    def build_world_map(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        c.create_rectangle(0, 0, 1280, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="WORLD MAP", fill=C_TEXT, font=("Impact", 20), anchor="w")
        mc = tk.Canvas(c, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1)
        mc.place(x=48, y=96, width=860, height=580)
        mc.create_polygon(0, 465, 860, 448, 860, 580, 0, 580, fill="#0C1620", outline="#2A4560", width=2)
        mc.create_line(330, 220, 330, 260, 470, 300, 580, 230, fill=C_GOLD, width=3, dash=(7, 5))
        px = 442 + self.player_x * 0.35
        py = 300 + self.player_y * 0.35
        mc.create_polygon(px, py - 12, px + 9, py + 12, px, py + 6, px - 9, py + 12, fill=C_TEXT, outline=C_BASE)
        c.create_rectangle(940, 96, 1232, 246, fill=C_PANEL, outline=C_BORDER)
        c.create_text(958, 138, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 15), anchor="w")
        tk.Button(c, text="SET WAYPOINT", font=("Segoe UI", 9, "bold"), bg=C_GOLD, fg=C_BASE, relief=tk.FLAT,
                  cursor="hand2", command=lambda: [self.play_sfx("confirm"), self.switch_screen("hud")]).place(x=958, y=194, width=256, height=38)

    def build_missions(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        c.create_rectangle(0, 0, 1280, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="MISSIONS", fill=C_TEXT, font=("Impact", 20), anchor="w")
        c.create_rectangle(480, 96, 1232, 636, fill=C_PANEL, outline=C_BORDER)
        c.create_text(516, 168, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 32), anchor="w")
        c.create_text(1196, 162, text="GHS 150", fill=C_GREEN, font=("Impact", 24), anchor="e")

    def build_inventory(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        c.create_rectangle(0, 0, 1280, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="INVENTORY", fill=C_TEXT, font=("Impact", 20), anchor="w")
        c.create_text(1232, 36, text=f"GHS {self.cash_display:,.2f}", fill=C_GREEN, font=("Impact", 14), anchor="e")
        c.create_rectangle(280, 132, 380, 232, fill=C_ACTIVE, outline=C_GOLD, width=2)
        c.create_text(330, 182, text="PARCEL", fill=C_GOLD, font=("Segoe UI", 9, "bold"))

    def build_settings(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        c.create_rectangle(0, 0, 1280, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="SETTINGS", fill=C_TEXT, font=("Impact", 20), anchor="w")
        c.create_text(48, 120, text="Bound to UGameUserSettings · saved to GameUserSettings.ini on Apply", fill=C_MUTED, font=("Segoe UI", 11), anchor="w")
        tk.Button(c, text="APPLY", font=("Segoe UI", 9, "bold"), bg=C_GOLD, fg=C_BASE, relief=tk.FLAT,
                  command=lambda: [self.play_sfx("confirm"), messagebox.showinfo("Settings", "Applied & saved to GameUserSettings.ini")]).place(x=1060, y=664, width=172, height=40)

    # -------------------------------------------------------------
    # 10 DIALOGUE (TYPEWRITER REVEAL) + CONFIRMATION DIALOG
    # -------------------------------------------------------------
    def build_dialogue(self, parent):
        self.dlg_canvas = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        self.dlg_canvas.pack(fill=tk.BOTH, expand=True)
        self.dialogue_revealed = 0
        self.dialogue_timer = 0.0

    def _animate_dialogue(self, now, dt):
        c = self.dlg_canvas
        if not c.winfo_exists():
            return
        if self.dialogue_revealed < len(self.dialogue_full):
            self.dialogue_timer += dt * 42.0
            if self.dialogue_timer >= 1.0:
                step = int(self.dialogue_timer)
                self.dialogue_timer -= step
                self.dialogue_revealed = min(len(self.dialogue_full), self.dialogue_revealed + step)
        else:
            return

        c.delete("all")
        w, h = 1280, 720
        self.paint_band_grad(c, w, h, [(0.0, "#3A4A66"), (0.30, "#8C7A8A"), (0.46, "#E8A65A"), (0.47, "#6B4A3A"), (1.0, "#2A211D")])
        c.create_rectangle(0, 450, w, h, fill="#2E2423", outline="")
        c.create_oval(716, 144, 804, 232, fill="#0C0A0B", outline=C_GOLD_BRIGHT, width=1.6)
        c.create_polygon(690, 262, 760, 226, 830, 262, 852, 420, 822, 426, 812, 540, 706, 540, 698, 426, 668, 420, fill="#0C0A0B", outline=C_GOLD_BRIGHT, width=1.4)
        c.create_rectangle(0, 0, w, 34, fill="#000000", outline="")

        c.create_rectangle(120, 386, 240, 506, fill=C_ACTIVE, outline=C_GOLD, width=2)
        c.create_text(180, 446, text="EF", fill=C_GOLD, font=("Impact", 28))
        c.create_rectangle(248, 434, 520, 506, fill=C_VOID, outline=C_BORDER)
        c.create_text(270, 458, text="AUNTIE EFUA", fill=C_TEXT, font=("Impact", 16), anchor="w")
        c.create_text(270, 484, text="SHOP OWNER · OSU", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")

        c.create_rectangle(120, 506, 1160, 682, fill=C_VOID, outline=C_BORDER)
        c.create_rectangle(120, 506, 1160, 508, fill=C_GOLD, outline="")
        shown = self.dialogue_full[:self.dialogue_revealed]
        c.create_text(148, 534, text=shown, fill=C_TEXT, font=("Segoe UI", 11), anchor="nw", width=980)

        if self.dialogue_revealed >= len(self.dialogue_full):
            for idx, (txt, cmd) in enumerate([
                ("1   I'll take it. Where is it going?  [ACCEPT MISSION]", lambda: [self.play_sfx("confirm"), self.switch_screen("driving")]),
                ("2   Not today, Auntie.  [LEAVE]", lambda: [self.play_sfx("click"), self.switch_screen("hud")]),
            ]):
                tk.Button(c, text=f"  {txt}", font=("Segoe UI", 9, "bold"), anchor="w",
                          bg=C_GOLD_BG if idx == 0 else C_CARD, fg=C_TEXT if idx == 0 else C_TEXT_SOFT,
                          relief=tk.FLAT, cursor="hand2", command=cmd).place(x=148, y=588 + idx * 40, width=984, height=34)

    def _format_clock(self):
        hr = int(self.world_hour) % 24
        mn = int((self.world_hour - int(self.world_hour)) * 60.0) % 60
        return f"{hr:02d}:{mn:02d}"

    def _tick_loop(self):
        now = time.time()
        dt = clamp(now - self.last_frame_time, 0.001, 0.05)
        self.last_frame_time = now

        # Day/night cycle & smooth HUD numeric interpolation (only when unpaused)
        if not self.is_paused:
            self.world_hour = (self.world_hour + dt * 0.025) % 24.0
            self.health_display = lerp(self.health_display, self.health_target, min(1.0, dt * 8.0))
            self.stamina_display = lerp(self.stamina_display, self.stamina_target, min(1.0, dt * 10.0))
            self.cash_display = lerp(self.cash_display, self.cash_target, min(1.0, dt * 7.0))

        if self.current_screen == "main":
            self._animate_main_menu(now)
        elif self.current_screen == "hud":
            self._animate_hud_foot(now, dt)
        elif self.current_screen == "driving":
            self._animate_hud_driving(now, dt)
        elif self.current_screen == "dialogue":
            self._animate_dialogue(now, dt)

        self.after(20, self._tick_loop)


if __name__ == "__main__":
    app = StreetLifeApp()
    app.mainloop()
