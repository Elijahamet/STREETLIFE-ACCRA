"""
STREETLIFE: ACCRA - AAA Game UI Interactive Simulator & Runtime Player
Simulates the Unreal Engine 5 UMG User Interface System built for STREETLIFE: ACCRA.
"""

import sys
import math
import time
import tkinter as tk
from tkinter import ttk, messagebox

# --- PALETTE ---
C_BG = "#08090B"          # Deep Charcoal Near-Black
C_PANEL = "#11141A"       # Surface Card
C_BORDER = "#1E2430"      # Muted Border
C_GOLD = "#E5A93C"        # Accra Gold Accent
C_GOLD_DIM = "#997028"    # Dim Gold
C_GREEN = "#10B981"       # Cedi Emerald Green
C_RED = "#EF4444"         # Danger / Health Red
C_BLUE = "#3B82F6"        # Stamina Blue
C_TEXT = "#F3F4F6"        # Off-White
C_TEXT_MUTED = "#9CA3AF"  # Slate Gray
C_ACCENT_BG = "#1A202C"   # Input Background

class StreetLifeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("STREETLIFE: ACCRA - AAA UI Simulator (UE 5.4 UMG System)")
        self.geometry("1280x800")
        self.minsize(1024, 680)
        self.configure(bg=C_BG)

        # Simulation State
        self.current_screen = "hud"  # default to HUD
        self.player_hp = 85.0
        self.player_stamina = 92.0
        self.player_money = 14850
        self.player_speed = 68.0
        self.player_fuel = 78.0
        self.is_driving = True
        self.compass_angle = 45.0
        self.speed_accelerating = False
        self.notifications = []
        self.notification_timer = 0

        # Build UI
        self.create_header()
        self.create_body()
        self.switch_screen("hud")

        # Start animation loop
        self.animate_loop()

    def create_header(self):
        header = tk.Frame(self, bg="#0D1016", height=50)
        header.pack(side=tk.TOP, fill=tk.X)

        title_lbl = tk.Label(
            header,
            text="STREETLIFE: ACCRA",
            font=("Segoe UI", 13, "bold"),
            fg=C_GOLD,
            bg="#0D1016"
        )
        title_lbl.pack(side=tk.LEFT, padx=15, pady=8)

        tagline = tk.Label(
            header,
            text="|  YOUR CITY. YOUR STORY. YOUR RULES.",
            font=("Segoe UI", 9, "italic"),
            fg=C_TEXT_MUTED,
            bg="#0D1016"
        )
        tagline.pack(side=tk.LEFT, padx=5, pady=8)

        # Quick Switcher Buttons
        btn_frame = tk.Frame(header, bg="#0D1016")
        btn_frame.pack(side=tk.RIGHT, padx=15)

        screens = [
            ("IN-GAME HUD", "hud"),
            ("MAIN MENU", "main_menu"),
            ("CHARACTER CREATION", "char_creation"),
            ("WORLD MAP", "map"),
            ("MISSIONS", "missions"),
            ("INVENTORY", "inventory"),
            ("PAUSE MENU", "pause"),
            ("SETTINGS", "settings"),
            ("DIALOGUE", "dialogue"),
        ]

        self.nav_buttons = {}
        for text, key in screens:
            b = tk.Button(
                btn_frame,
                text=text,
                font=("Segoe UI", 8, "bold"),
                bg="#161B24",
                fg=C_TEXT_MUTED,
                activebackground=C_GOLD,
                activeforeground=C_BG,
                relief=tk.FLAT,
                bd=0,
                padx=8,
                pady=4,
                cursor="hand2",
                command=lambda k=key: self.switch_screen(k)
            )
            b.pack(side=tk.LEFT, padx=2, pady=6)
            self.nav_buttons[key] = b

    def create_body(self):
        self.container = tk.Frame(self, bg=C_BG)
        self.container.pack(fill=tk.BOTH, expand=True)

    def switch_screen(self, screen_name):
        self.current_screen = screen_name
        for k, btn in self.nav_buttons.items():
            if k == screen_name:
                btn.configure(bg=C_GOLD, fg=C_BG)
            else:
                btn.configure(bg="#161B24", fg=C_TEXT_MUTED)

        # Clear container
        for child in self.container.winfo_children():
            child.destroy()

        if screen_name == "hud":
            self.render_hud(self.container)
        elif screen_name == "main_menu":
            self.render_main_menu(self.container)
        elif screen_name == "char_creation":
            self.render_char_creation(self.container)
        elif screen_name == "map":
            self.render_map(self.container)
        elif screen_name == "missions":
            self.render_missions(self.container)
        elif screen_name == "inventory":
            self.render_inventory(self.container)
        elif screen_name == "pause":
            self.render_pause(self.container)
        elif screen_name == "settings":
            self.render_settings(self.container)
        elif screen_name == "dialogue":
            self.render_dialogue(self.container)

    # -------------------------------------------------------------
    # SCREEN 1: IN-GAME HUD
    # -------------------------------------------------------------
    def render_hud(self, parent):
        canvas = tk.Canvas(parent, bg="#05070A", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        self.hud_canvas = canvas

        # World simulation background grid
        w, h = 1280, 750
        # Draw simulated 3D road perspective
        horizon_y = h * 0.45
        canvas.create_rectangle(0, 0, w, horizon_y, fill="#070A10", outline="")
        canvas.create_rectangle(0, horizon_y, w, h, fill="#0F141C", outline="")

        # City Skyline Silhouette
        skyline_pts = [0, horizon_y]
        for x in range(0, w + 40, 40):
            block_h = 30 + ((x * 13) % 90)
            skyline_pts.extend([x, horizon_y - block_h, x + 35, horizon_y - block_h])
        skyline_pts.extend([w, horizon_y])
        canvas.create_polygon(skyline_pts, fill="#040608", outline="")

        # Horizon Glow (Warm Gold sunset)
        canvas.create_line(0, horizon_y, w, horizon_y, fill=C_GOLD_DIM, width=2)

        # Road lines
        center_x = w * 0.5
        canvas.create_polygon(center_x - 10, horizon_y, center_x + 10, horizon_y,
                              w * 0.8, h, w * 0.2, h, fill="#151A24", outline="#222A38")
        canvas.create_line(center_x, horizon_y, center_x, h, fill=C_GOLD, dash=(15, 15), width=3)

        # --- TOP RIGHT: TIME, MONEY, LOCATION ---
        tr_x, tr_y = w - 240, 25
        canvas.create_rectangle(tr_x - 10, tr_y - 5, w - 20, tr_y + 85, fill="#0B0E14", outline=C_BORDER, width=1)
        canvas.create_text(w - 30, tr_y + 12, text="21:15  |  DUSK", fill=C_TEXT_MUTED, font=("Segoe UI", 9, "bold"), anchor="e")
        canvas.create_text(w - 30, tr_y + 38, text=f"GH₵ {self.player_money:,}", fill=C_GREEN, font=("Segoe UI", 16, "bold"), anchor="e")
        canvas.create_text(w - 30, tr_y + 65, text="📍 OSU / OXFORD STREET", fill=C_GOLD, font=("Segoe UI", 9, "bold"), anchor="e")

        # --- TOP LEFT: MISSION TRACKER ---
        tl_x, tl_y = 30, 25
        canvas.create_rectangle(tl_x, tl_y, tl_x + 360, tl_y + 80, fill="#0B0E14", outline=C_BORDER, width=1)
        canvas.create_rectangle(tl_x, tl_y, tl_x + 4, tl_y + 80, fill=C_GOLD, outline="")
        canvas.create_text(tl_x + 15, tl_y + 16, text="MAIN MISSION: FIRST DELIVERY", fill=C_GOLD, font=("Segoe UI", 10, "bold"), anchor="w")
        canvas.create_text(tl_x + 15, tl_y + 38, text="• Pick up container at Jamestown Market", fill=C_TEXT, font=("Segoe UI", 9), anchor="w")
        canvas.create_text(tl_x + 15, tl_y + 58, text="WAYPOINT: 340m (SW)", fill=C_TEXT_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")

        # --- CENTER: INTERACTION PROMPT ---
        canvas.create_rectangle(center_x - 130, h - 140, center_x + 130, h - 105, fill="#0B0E14", outline=C_GOLD, width=1)
        canvas.create_rectangle(center_x - 120, h - 132, center_x - 98, h - 113, fill=C_GOLD, outline="")
        canvas.create_text(center_x - 109, h - 122, text="E", fill=C_BG, font=("Segoe UI", 9, "bold"))
        canvas.create_text(center_x - 85, h - 122, text="ENTER VEHICLE / TALK", fill=C_TEXT, font=("Segoe UI", 9, "bold"), anchor="w")

        # --- CONTROLS OVERLAY FOR SIMULATION ---
        ctrl_frame = tk.Frame(canvas, bg="#0B0E14", highlightbackground=C_BORDER, highlightthickness=1)
        ctrl_frame.place(x=center_x - 180, y=h - 85)

        tk.Button(ctrl_frame, text="GAS (+15 km/h)", bg="#161B24", fg=C_GREEN, font=("Segoe UI", 8, "bold"),
                  relief=tk.FLAT, padx=6, command=self.hud_accelerate).pack(side=tk.LEFT, padx=4, pady=4)
        tk.Button(ctrl_frame, text="BRAKE", bg="#161B24", fg=C_RED, font=("Segoe UI", 8, "bold"),
                  relief=tk.FLAT, padx=6, command=self.hud_brake).pack(side=tk.LEFT, padx=4, pady=4)
        tk.Button(ctrl_frame, text="TAKE DAMAGE", bg="#161B24", fg=C_RED, font=("Segoe UI", 8, "bold"),
                  relief=tk.FLAT, padx=6, command=self.hud_damage).pack(side=tk.LEFT, padx=4, pady=4)
        tk.Button(ctrl_frame, text="ADD GH₵500", bg="#161B24", fg=C_GOLD, font=("Segoe UI", 8, "bold"),
                  relief=tk.FLAT, padx=6, command=self.hud_add_money).pack(side=tk.LEFT, padx=4, pady=4)
        tk.Button(ctrl_frame, text="TRIGGER NOTIFICATION", bg="#161B24", fg=C_TEXT, font=("Segoe UI", 8, "bold"),
                  relief=tk.FLAT, padx=6, command=self.trigger_sample_notification).pack(side=tk.LEFT, padx=4, pady=4)

        # Dynamic elements are redrawn in animate_hud()

    def hud_accelerate(self):
        self.player_speed = min(220.0, self.player_speed + 15.0)
        self.compass_angle = (self.compass_angle + 6) % 360

    def hud_brake(self):
        self.player_speed = max(0.0, self.player_speed - 20.0)

    def hud_damage(self):
        self.player_hp = max(10.0, self.player_hp - 15.0)
        self.trigger_notification("WARNING", "Player took 15 damage!", C_RED)

    def hud_add_money(self):
        self.player_money += 500
        self.trigger_notification("REWARD", "Received GH₵ 500 for delivery!", C_GREEN)

    def trigger_sample_notification(self):
        self.trigger_notification("MISSION UPDATE", "Checkpoint reached at Makola Square", C_GOLD)

    def trigger_notification(self, title, msg, color=C_GOLD):
        self.notifications.append((title, msg, color, time.time() + 4.0))

    def animate_hud(self):
        if not hasattr(self, 'hud_canvas') or not self.hud_canvas.winfo_exists():
            return

        c = self.hud_canvas
        w = c.winfo_width() or 1280
        h = c.winfo_height() or 750

        # Delete previous dynamic HUD tags
        c.delete("dynamic_hud")

        # --- BOTTOM LEFT: MINIMAP RADAR ---
        mm_cx, mm_cy, mm_r = 110, h - 110, 75
        # Background disk
        c.create_oval(mm_cx - mm_r, mm_cy - mm_r, mm_cx + mm_r, mm_cy + mm_r,
                      fill="#06090E", outline=C_GOLD, width=2, tags="dynamic_hud")
        # Grid lines
        c.create_line(mm_cx - mm_r, mm_cy, mm_cx + mm_r, mm_cy, fill="#121822", tags="dynamic_hud")
        c.create_line(mm_cx, mm_cy - mm_r, mm_cx, mm_cy + mm_r, fill="#121822", tags="dynamic_hud")
        c.create_oval(mm_cx - 40, mm_cy - 40, mm_cx + 40, mm_cy + 40, outline="#162030", tags="dynamic_hud")

        # Radar Sweep
        sweep_ang = math.radians(time.time() * 90 % 360)
        sx = mm_cx + mm_r * math.cos(sweep_ang)
        sy = mm_cy + mm_r * math.sin(sweep_ang)
        c.create_line(mm_cx, mm_cy, sx, sy, fill="#23354B", width=1, tags="dynamic_hud")

        # Waypoint (Gold Diamond)
        wp_x = mm_cx + 35 * math.cos(math.radians(110))
        wp_y = mm_cy + 35 * math.sin(math.radians(110))
        c.create_polygon(wp_x, wp_y - 6, wp_x + 6, wp_y, wp_x, wp_y + 6, wp_x - 6, wp_y,
                         fill=C_GOLD, outline=C_BG, tags="dynamic_hud")

        # Player Arrow (rotates with compass_angle)
        rad = math.radians(self.compass_angle)
        tip_x = mm_cx + 12 * math.sin(rad)
        tip_y = mm_cy - 12 * math.cos(rad)
        bl_x = mm_cx - 8 * math.sin(rad) - 6 * math.cos(rad)
        bl_y = mm_cy + 8 * math.cos(rad) - 6 * math.sin(rad)
        br_x = mm_cx - 8 * math.sin(rad) + 6 * math.cos(rad)
        br_y = mm_cy + 8 * math.cos(rad) + 6 * math.sin(rad)
        c.create_polygon(tip_x, tip_y, bl_x, bl_y, mm_cx, mm_cy, br_x, br_y,
                         fill=C_TEXT, outline=C_GOLD, width=1.5, tags="dynamic_hud")

        # Compass North indicator
        c.create_text(mm_cx, mm_cy - mm_r - 8, text="N", fill=C_GOLD, font=("Segoe UI", 8, "bold"), tags="dynamic_hud")

        # --- BOTTOM RIGHT: HEALTH, STAMINA & SPEEDOMETER ---
        br_x, br_y = w - 250, h - 140

        # Health Bar
        c.create_rectangle(br_x, br_y, br_x + 220, br_y + 14, fill="#161B24", outline=C_BORDER, tags="dynamic_hud")
        hp_w = max(0, 220 * (self.player_hp / 100.0))
        c.create_rectangle(br_x, br_y, br_x + hp_w, br_y + 14, fill=C_RED, outline="", tags="dynamic_hud")
        c.create_text(br_x - 10, br_y + 7, text="HP", fill=C_RED, font=("Segoe UI", 7, "bold"), anchor="e", tags="dynamic_hud")

        # Stamina Bar
        c.create_rectangle(br_x, br_y + 20, br_x + 220, br_y + 30, fill="#161B24", outline=C_BORDER, tags="dynamic_hud")
        stam_w = max(0, 220 * (self.player_stamina / 100.0))
        c.create_rectangle(br_x, br_y + 20, br_x + stam_w, br_y + 30, fill=C_BLUE, outline="", tags="dynamic_hud")
        c.create_text(br_x - 10, br_y + 25, text="STA", fill=C_BLUE, font=("Segoe UI", 7, "bold"), anchor="e", tags="dynamic_hud")

        # Vehicle Speedometer Display
        c.create_rectangle(br_x, br_y + 42, br_x + 220, br_y + 120, fill="#0B0E14", outline=C_BORDER, tags="dynamic_hud")
        c.create_text(br_x + 70, br_y + 80, text=f"{int(self.player_speed):03d}", fill=C_TEXT,
                      font=("Segoe UI", 32, "bold"), anchor="center", tags="dynamic_hud")
        c.create_text(br_x + 70, br_y + 105, text="KM / H", fill=C_GOLD, font=("Segoe UI", 8, "bold"), tags="dynamic_hud")

        # Gear & RPM Dial representation
        gear = "1" if self.player_speed < 30 else ("2" if self.player_speed < 70 else ("3" if self.player_speed < 110 else "4"))
        c.create_text(br_x + 135, br_y + 65, text=f"GEAR {gear}", fill=C_TEXT_MUTED, font=("Segoe UI", 9, "bold"), tags="dynamic_hud")
        c.create_text(br_x + 135, br_y + 85, text=f"FUEL: {int(self.player_fuel)}%", fill=C_GREEN, font=("Segoe UI", 8, "bold"), tags="dynamic_hud")
        c.create_text(br_x + 135, br_y + 103, text="STATUS: SPORT", fill=C_GOLD_DIM, font=("Segoe UI", 8), tags="dynamic_hud")

        # --- NOTIFICATIONS POPUPS (TOP RIGHT STACK) ---
        now = time.time()
        self.notifications = [n for n in self.notifications if n[3] > now]
        notif_y = 120
        for title, msg, col, expiry in self.notifications:
            c.create_rectangle(w - 320, notif_y, w - 20, notif_y + 45, fill="#0E121A", outline=col, width=1.5, tags="dynamic_hud")
            c.create_rectangle(w - 320, notif_y, w - 316, notif_y + 45, fill=col, outline="", tags="dynamic_hud")
            c.create_text(w - 305, notif_y + 14, text=title, fill=col, font=("Segoe UI", 8, "bold"), anchor="w", tags="dynamic_hud")
            c.create_text(w - 305, notif_y + 30, text=msg, fill=C_TEXT, font=("Segoe UI", 8), anchor="w", tags="dynamic_hud")
            notif_y += 55

    # -------------------------------------------------------------
    # SCREEN 2: MAIN MENU
    # -------------------------------------------------------------
    def render_main_menu(self, parent):
        canvas = tk.Canvas(parent, bg="#07080B", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)

        w, h = 1280, 750
        # Cinematic Background Aesthetics
        canvas.create_rectangle(0, 0, w, h, fill="#080B10", outline="")
        # Atmospheric Gold Gradient Glow
        for i in range(12):
            canvas.create_oval(w * 0.7 - i * 35, h * 0.3 - i * 25, w * 0.7 + i * 35, h * 0.3 + i * 25,
                               outline="", fill="#1A150A")

        # Title / Logo
        canvas.create_text(100, 110, text="STREETLIFE", fill=C_TEXT, font=("Segoe UI", 48, "bold"), anchor="w")
        canvas.create_text(100, 175, text="ACCRA", fill=C_GOLD, font=("Segoe UI", 52, "bold"), anchor="w")
        canvas.create_text(105, 220, text="YOUR CITY. YOUR STORY. YOUR RULES.", fill=C_TEXT_MUTED, font=("Segoe UI", 12, "bold"), anchor="w")
        canvas.create_line(100, 235, 450, 235, fill=C_GOLD, width=3)

        # Menu Options
        options = [
            ("1. NEW GAME", lambda: self.switch_screen("char_creation")),
            ("2. CONTINUE", lambda: self.switch_screen("hud")),
            ("3. LOAD GAME", lambda: messagebox.showinfo("Load Game", "Slots Available: Slot 1 (Osu, Level 4), Slot 2 (Jamestown, Level 1)")),
            ("4. WORLD MAP", lambda: self.switch_screen("map")),
            ("5. SETTINGS", lambda: self.switch_screen("settings")),
            ("6. CREDITS", lambda: messagebox.showinfo("Credits", "STREETLIFE: ACCRA\nLead UI Architect: DeepMind Agent\nPlatform: Unreal Engine 5")),
            ("7. EXIT TO DESKTOP", self.destroy),
        ]

        menu_frame = tk.Frame(canvas, bg="#080B10")
        menu_frame.place(x=100, y=260)

        for text, cmd in options:
            btn = tk.Button(
                menu_frame,
                text=text,
                font=("Segoe UI", 13, "bold"),
                bg="#0D1118",
                fg=C_TEXT,
                activebackground=C_GOLD,
                activeforeground=C_BG,
                relief=tk.FLAT,
                bd=0,
                padx=16,
                pady=10,
                anchor="w",
                width=24,
                cursor="hand2",
                command=cmd
            )
            btn.pack(pady=4, fill=tk.X)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#1E2738", fg=C_GOLD))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg="#0D1118", fg=C_TEXT))

        # Bottom Info Bar
        canvas.create_text(100, h - 60, text="UNREAL ENGINE 5.4  •  DIRECTX 12  •  LUMEN GLOBAL ILLUMINATION",
                           fill="#4B5563", font=("Segoe UI", 9, "bold"), anchor="w")

    # -------------------------------------------------------------
    # SCREEN 3: CHARACTER CREATION
    # -------------------------------------------------------------
    def render_char_creation(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=40, pady=25)

        # Left Column: Customization Controls
        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=25, pady=20)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(left, text="CHARACTER IDENTITY & CUSTOMIZATION", font=("Segoe UI", 16, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w", pady=(0, 15))

        # Name
        tk.Label(left, text="CHARACTER FULL NAME", font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        name_ent = tk.Entry(left, font=("Segoe UI", 11), bg=C_ACCENT_BG, fg=C_TEXT, insertbackground=C_GOLD, relief=tk.FLAT, bd=4)
        name_ent.insert(0, "Kofi Mensah")
        name_ent.pack(fill=tk.X, pady=(4, 15))

        # Gender
        tk.Label(left, text="GENDER PRESET", font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        g_frame = tk.Frame(left, bg=C_PANEL)
        g_frame.pack(fill=tk.X, pady=(4, 15))
        tk.Button(g_frame, text="MALE", bg=C_GOLD, fg=C_BG, font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=20, pady=6).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(g_frame, text="FEMALE", bg="#1A202C", fg=C_TEXT, font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=20, pady=6).pack(side=tk.LEFT)

        # Skin Tone
        tk.Label(left, text="SKIN TONE PRESET", font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        st_frame = tk.Frame(left, bg=C_PANEL)
        st_frame.pack(fill=tk.X, pady=(4, 15))
        tones = ["#26190F", "#3B2219", "#563321", "#7A4930", "#A06443"]
        for tone in tones:
            btn = tk.Button(st_frame, bg=tone, width=4, height=2, relief=tk.FLAT, cursor="hand2")
            btn.pack(side=tk.LEFT, padx=3)

        # Hairstyle
        tk.Label(left, text="HAIRSTYLE", font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        hair_cb = ttk.Combobox(left, values=["Low Fade Cut", "Dreadlock Locs", "Textured Afro", "Cornrow Braids", "Buzz Cut"], state="readonly")
        hair_cb.current(0)
        hair_cb.pack(fill=tk.X, pady=(4, 15))

        # Clothing Preset
        tk.Label(left, text="STARTING ATTIRE", font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        outfit_cb = ttk.Combobox(left, values=["Accra Streetwear (Osu Tee & Jeans)", "Black Star Tracksuit", "Kente Pattern Casual Bomber", "Linen City Shirt & Chinos"], state="readonly")
        outfit_cb.current(0)
        outfit_cb.pack(fill=tk.X, pady=(4, 20))

        # Confirm Button
        btn_box = tk.Frame(left, bg=C_PANEL)
        btn_box.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Button(btn_box, text="CONFIRM & ENTER ACCRA", font=("Segoe UI", 11, "bold"), bg=C_GOLD, fg=C_BG,
                  relief=tk.FLAT, pady=10, cursor="hand2", command=lambda: [self.trigger_notification("WELCOME", "Character initialized! Entering Osu...", C_GREEN), self.switch_screen("hud")]).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        tk.Button(btn_box, text="CANCEL", font=("Segoe UI", 11, "bold"), bg="#1A202C", fg=C_TEXT_MUTED,
                  relief=tk.FLAT, pady=10, cursor="hand2", command=lambda: self.switch_screen("main_menu")).pack(side=tk.LEFT)

        # Right Column: 3D Preview Frame
        right = tk.Frame(pan, bg="#0A0D12", highlightbackground=C_BORDER, highlightthickness=1)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(20, 0))

        canvas = tk.Canvas(right, bg="#0A0D12", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)

        canvas.create_text(250, 30, text="REALTIME 3D CHARACTER PREVIEW", fill=C_TEXT_MUTED, font=("Segoe UI", 10, "bold"))
        # Character Silhouette & Mesh Representation
        canvas.create_oval(200, 100, 300, 200, fill="#2A3445", outline=C_GOLD, width=2) # Head
        canvas.create_polygon(160, 210, 340, 210, 310, 480, 190, 480, fill="#1D2430", outline="") # Torso
        canvas.create_line(210, 480, 200, 640, fill="#121822", width=35) # Left Leg
        canvas.create_line(290, 480, 300, 640, fill="#121822", width=35) # Right Leg
        canvas.create_text(250, 150, text="KOFI", fill=C_GOLD, font=("Segoe UI", 12, "bold"))
        canvas.create_text(250, 560, text="ROTATION [LMB DRAG]  •  ZOOM [SCROLL]", fill="#4B5563", font=("Segoe UI", 8, "bold"))

    # -------------------------------------------------------------
    # SCREEN 4: WORLD MAP
    # -------------------------------------------------------------
    def render_map(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        # Header Info
        hdr = tk.Frame(pan, bg=C_PANEL, padx=15, pady=10)
        hdr.pack(fill=tk.X, pady=(0, 10))
        tk.Label(hdr, text="CITY OF ACCRA - TACTICAL SATELLITE MAP", font=("Segoe UI", 13, "bold"), fg=C_GOLD, bg=C_PANEL).pack(side=tk.LEFT)
        tk.Label(hdr, text="FILTER: ALL LOCATIONS (12)", font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(side=tk.RIGHT)

        # Map Canvas
        canvas = tk.Canvas(pan, bg="#070A0F", highlightbackground=C_BORDER, highlightthickness=1)
        canvas.pack(fill=tk.BOTH, expand=True)

        # Coastline (Gulf of Guinea)
        w, h = 1200, 620
        canvas.create_polygon(0, h * 0.75, w * 0.3, h * 0.7, w * 0.6, h * 0.8, w, h * 0.65, w, h, 0, h, fill="#0A1626", outline="")
        canvas.create_line(0, h * 0.75, w * 0.3, h * 0.7, w * 0.6, h * 0.8, w, h * 0.65, fill="#1A3452", width=3)
        canvas.create_text(w * 0.5, h * 0.9, text="GULF OF GUINEA (ATLANTIC OCEAN)", fill="#1B385C", font=("Segoe UI", 11, "bold"))

        # City Districts & Roads
        districts = [
            ("JAMESTOWN", 220, 360, "HISTORICAL FISHING & BOXING HUB"),
            ("MAKOLA MARKET", 410, 240, "COMMERCIAL TRADING DISTRICT"),
            ("OSU / OXFORD ST", 620, 330, "ENTERTAINMENT & NIGHTLIFE"),
            ("AIRPORT CITY", 750, 160, "BUSINESS TOWERS & HOTELS"),
            ("CANTONMENTS", 650, 230, "EMBASSIES & LUXURY ESTATES"),
            ("LABADI BEACH", 950, 420, "RESORTS & BEACH CULTURE"),
            ("TEMA HARBOUR", 1100, 280, "INDUSTRIAL FREIGHT TERMINAL"),
        ]

        # Draw connecting arterial highways
        coords = [(d[1], d[2]) for d in districts]
        for i in range(len(coords) - 1):
            canvas.create_line(coords[i][0], coords[i][1], coords[i+1][0], coords[i+1][1], fill="#1C2636", width=4)

        for name, dx, dy, desc in districts:
            # District boundary circle
            canvas.create_oval(dx - 60, dy - 60, dx + 60, dy + 60, outline="#182333", width=1)
            canvas.create_text(dx, dy - 15, text=name, fill=C_TEXT, font=("Segoe UI", 9, "bold"))
            canvas.create_text(dx, dy + 2, text=desc, fill=C_TEXT_MUTED, font=("Segoe UI", 7))

        # Points of Interest (POIs)
        pois = [
            (210, 380, C_GOLD, "MAIN MISSION: FIRST DELIVERY"),
            (620, 330, C_GREEN, "PLAYER LOCATION (YOU ARE HERE)"),
            (420, 260, C_BLUE, "SAFEHOUSE: MAKOLA APARTMENT"),
            (780, 170, "#F59E0B, HIGH ROLLER CASINO", "CASINO"),
            (640, 350, "#8B5CF6", "LUXURY CAR SHOWROOM"),
        ]

        for px, py, col, lbl in pois:
            canvas.create_oval(px - 7, py - 7, px + 7, py + 7, fill=col, outline=C_BG, width=2)
            canvas.create_text(px + 12, py, text=lbl, fill=col, font=("Segoe UI", 8, "bold"), anchor="w")

    # -------------------------------------------------------------
    # SCREEN 5: MISSIONS
    # -------------------------------------------------------------
    def render_missions(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=40, pady=25)

        # Left Column: Mission Directory
        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, width=380, padx=15, pady=15)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        left.pack_propagate(False)

        tk.Label(left, text="MISSION DIRECTORY", font=("Segoe UI", 14, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w", pady=(0, 10))

        missions = [
            ("FIRST DELIVERY", "MAIN STORY", "IN PROGRESS", C_GOLD),
            ("AIRPORT CONTRABAND", "SIDE CONTRACT", "AVAILABLE", C_GREEN),
            ("JAMESTOWN SPARRING", "REPUTATION", "AVAILABLE", C_BLUE),
            ("STREET TAXI SHIFT", "INCOME WORK", "AVAILABLE", C_TEXT_MUTED),
            ("ARRIVAL AT CIRCLE", "MAIN STORY", "COMPLETED", "#4B5563"),
        ]

        for title, cat, status, col in missions:
            card = tk.Frame(left, bg="#161B24", padx=10, pady=8, highlightbackground=C_BORDER, highlightthickness=1)
            card.pack(fill=tk.X, pady=4)
            tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg="#161B24").pack(anchor="w")
            b_box = tk.Frame(card, bg="#161B24")
            b_box.pack(fill=tk.X, pady=(4, 0))
            tk.Label(b_box, text=cat, font=("Segoe UI", 8, "bold"), fg=C_TEXT_MUTED, bg="#161B24").pack(side=tk.LEFT)
            tk.Label(b_box, text=status, font=("Segoe UI", 8, "bold"), fg=col, bg="#161B24").pack(side=tk.RIGHT)

        # Right Column: Mission Details
        right = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=25, pady=20)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(right, text="MAIN MISSION: FIRST DELIVERY", font=("Segoe UI", 18, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w")
        tk.Label(right, text="GIVER: UNCLE KWAME  •  LOCATION: JAMESTOWN  •  DIFFICULTY: NORMAL",
                 font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w", pady=(2, 20))

        desc_text = (
            "You have just arrived in Accra with empty pockets. Uncle Kwame has agreed to introduce you to "
            "his distribution network, but you must prove your reliability first.\n\n"
            "Pick up a sealed parcel from local merchant 'Auntie Naa' in Jamestown Market, navigate the traffic "
            "through Osu Oxford Street, and deliver it to the safehouse without alerting city patrol officers."
        )
        tk.Label(right, text=desc_text, font=("Segoe UI", 10), fg=C_TEXT, bg=C_PANEL, justify=tk.LEFT, wraplength=550).pack(anchor="w", pady=(0, 20))

        # Objectives
        tk.Label(right, text="OBJECTIVES", font=("Segoe UI", 11, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w")
        objs = [
            ("✓ Speak with Uncle Kwame at Jamestown harbor", True),
            ("• Collect the sealed consignment from Auntie Naa", False),
            ("• Avoid vehicular damage during high-speed transit", False),
            ("• Deliver package to Safehouse 4 in Osu", False),
        ]
        for obj, done in objs:
            col = C_GREEN if done else C_TEXT
            tk.Label(right, text=obj, font=("Segoe UI", 9, "bold" if done else "normal"), fg=col, bg=C_PANEL).pack(anchor="w", pady=2)

        # Rewards Box
        rew_box = tk.Frame(right, bg="#151A24", padx=15, pady=12, highlightbackground=C_BORDER, highlightthickness=1)
        rew_box.pack(fill=tk.X, pady=(25, 0))
        tk.Label(rew_box, text="MISSION REWARDS", font=("Segoe UI", 10, "bold"), fg=C_GOLD, bg="#151A24").pack(anchor="w")
        tk.Label(rew_box, text="💰 GH₵ 2,500 CASH    •    ⭐ +450 STREET REPUTATION    •    🔑 SAFEHOUSE KEYCARD",
                 font=("Segoe UI", 9, "bold"), fg=C_GREEN, bg="#151A24").pack(anchor="w", pady=(4, 0))

    # -------------------------------------------------------------
    # SCREEN 6: INVENTORY
    # -------------------------------------------------------------
    def render_inventory(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=40, pady=25)

        # Left Column: Item Grid
        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=20, pady=15)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 20))

        tk.Label(left, text="INVENTORY & GEAR", font=("Segoe UI", 16, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w", pady=(0, 10))

        # Category Tabs
        cat_frame = tk.Frame(left, bg=C_PANEL)
        cat_frame.pack(fill=tk.X, pady=(0, 15))
        for cat in ["ALL (6)", "PERSONAL (2)", "CONSUMABLES (2)", "TOOLS (1)", "DOCUMENTS (1)"]:
            tk.Button(cat_frame, text=cat, font=("Segoe UI", 8, "bold"), bg="#18202C", fg=C_TEXT_MUTED,
                      relief=tk.FLAT, padx=8, pady=4).pack(side=tk.LEFT, padx=2)

        # Grid of Items
        grid = tk.Frame(left, bg=C_PANEL)
        grid.pack(fill=tk.BOTH, expand=True)

        items = [
            ("GHANA CARD", "Official ID Card", "DOC", 1),
            ("SMARTPHONE", "Encrypted Comms", "TOOL", 1),
            ("PLANTAIN CHIPS", "Restores 25 HP", "FOOD", 4),
            ("ENERGY DRINK", "Max Stamina Boost", "FOOD", 2),
            ("LOCKPICK SET", "Open Level 1 locks", "TOOL", 3),
            ("MOTORCYCLE KEY", "Sparks Boxer 150", "KEY", 1),
        ]

        for i, (name, desc, kind, qty) in enumerate(items):
            r, c = i // 3, i % 3
            card = tk.Frame(grid, bg="#151A24", highlightbackground=C_BORDER, highlightthickness=1, padx=12, pady=12)
            grid.grid_rowconfigure(r, weight=1)
            grid.grid_columnconfigure(c, weight=1)
            card.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")

            tk.Label(card, text=f"[{kind}]", font=("Segoe UI", 7, "bold"), fg=C_GOLD, bg="#151A24").pack(anchor="w")
            tk.Label(card, text=name, font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg="#151A24").pack(anchor="w", pady=(2, 4))
            tk.Label(card, text=desc, font=("Segoe UI", 8), fg=C_TEXT_MUTED, bg="#151A24").pack(anchor="w")
            tk.Label(card, text=f"QTY: x{qty}", font=("Segoe UI", 8, "bold"), fg=C_GREEN, bg="#151A24").pack(anchor="e", pady=(6, 0))

        # Right Column: Item Inspection Pane
        right = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, width=320, padx=20, pady=20)
        right.pack(side=tk.RIGHT, fill=tk.Y)
        right.pack_propagate(False)

        tk.Label(right, text="ITEM INSPECTION", font=("Segoe UI", 12, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w")
        tk.Label(right, text="PLANTAIN CHIPS", font=("Segoe UI", 16, "bold"), fg=C_TEXT, bg=C_PANEL).pack(anchor="w", pady=(10, 2))
        tk.Label(right, text="CATEGORY: CONSUMABLE  •  WEIGHT: 0.2 KG", font=("Segoe UI", 8, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w", pady=(0, 15))

        tk.Label(right, text="Freshly fried spiced plantain slices bought from a street vendor in Osu. Quick nutrition on the run.",
                 font=("Segoe UI", 9), fg=C_TEXT, bg=C_PANEL, wraplength=270, justify=tk.LEFT).pack(anchor="w", pady=(0, 20))

        tk.Button(right, text="USE ITEM (+25 HP)", font=("Segoe UI", 10, "bold"), bg=C_GREEN, fg=C_BG,
                  relief=tk.FLAT, pady=8, cursor="hand2", command=lambda: [self.set_hp(min(100.0, self.player_hp + 25.0)), self.trigger_notification("HEALTH", "+25 HP Restored!", C_GREEN)]).pack(fill=tk.X, pady=4)
        tk.Button(right, text="DROP ITEM", font=("Segoe UI", 10, "bold"), bg="#1A202C", fg=C_RED,
                  relief=tk.FLAT, pady=8, cursor="hand2").pack(fill=tk.X, pady=4)

    def set_hp(self, val):
        self.player_hp = val

    # -------------------------------------------------------------
    # SCREEN 7: PAUSE MENU
    # -------------------------------------------------------------
    def render_pause(self, parent):
        canvas = tk.Canvas(parent, bg="#05070A", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)

        w, h = 1280, 750
        # Dark Frosted Overlay
        canvas.create_rectangle(0, 0, w, h, fill="#07090DE0", outline="")

        canvas.create_text(w * 0.5, 90, text="GAME PAUSED", fill=C_GOLD, font=("Segoe UI", 32, "bold"))
        canvas.create_text(w * 0.5, 130, text="CURRENT DISTRICT: OSU  •  TIME: 21:15  •  WALLET: GH₵ 14,850",
                           fill=C_TEXT_MUTED, font=("Segoe UI", 10, "bold"))

        options = [
            ("RESUME GAME", lambda: self.switch_screen("hud")),
            ("WORLD MAP", lambda: self.switch_screen("map")),
            ("MISSIONS LOG", lambda: self.switch_screen("missions")),
            ("INVENTORY", lambda: self.switch_screen("inventory")),
            ("SETTINGS", lambda: self.switch_screen("settings")),
            ("SAVE GAME", lambda: [self.trigger_notification("SAVE", "Game saved to Slot 1 (Auto)", C_GREEN), self.switch_screen("hud")]),
            ("MAIN MENU", lambda: self.switch_screen("main_menu")),
        ]

        frame = tk.Frame(canvas, bg="#0A0E14")
        frame.place(relx=0.5, rely=0.55, anchor="center")

        for text, cmd in options:
            btn = tk.Button(frame, text=text, font=("Segoe UI", 11, "bold"), bg="#121720", fg=C_TEXT,
                            activebackground=C_GOLD, activeforeground=C_BG, relief=tk.FLAT, bd=0,
                            padx=30, pady=8, width=22, cursor="hand2", command=cmd)
            btn.pack(pady=4)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=C_GOLD, fg=C_BG))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg="#121720", fg=C_TEXT))

    # -------------------------------------------------------------
    # SCREEN 8: SETTINGS
    # -------------------------------------------------------------
    def render_settings(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=40, pady=25)

        tk.Label(pan, text="SYSTEM & GAMEPLAY SETTINGS", font=("Segoe UI", 18, "bold"), fg=C_GOLD, bg=C_BG).pack(anchor="w", pady=(0, 15))

        box = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=30, pady=25)
        box.pack(fill=tk.BOTH, expand=True)

        rows = [
            ("DISPLAY RESOLUTION", ["1920 x 1080 (16:9)", "2560 x 1440 (2K)", "3840 x 2160 (4K)", "1280 x 720 (720p)"]),
            ("WINDOW MODE", ["Fullscreen Exclusive", "Borderless Windowed", "Windowed"]),
            ("GRAPHICS QUALITY PRESET", ["Epic (Cinematic Lumen)", "High", "Medium", "Low (Performance)"]),
            ("RAYTRACING / LUMEN", ["Enabled (Hardware RT)", "Enabled (Software RT)", "Disabled"]),
            ("ANTI-ALIASING METHOD", ["TSR (Temporal Super Resolution)", "NVIDIA DLSS", "AMD FSR 3", "TAA"]),
        ]

        for lbl, opts in rows:
            r_frame = tk.Frame(box, bg=C_PANEL)
            r_frame.pack(fill=tk.X, pady=8)
            tk.Label(r_frame, text=lbl, font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg=C_PANEL, width=30, anchor="w").pack(side=tk.LEFT)
            cb = ttk.Combobox(r_frame, values=opts, state="readonly", width=35)
            cb.current(0)
            cb.pack(side=tk.LEFT)

        # Audio Volume Sliders
        aud_frame = tk.Frame(box, bg=C_PANEL)
        aud_frame.pack(fill=tk.X, pady=(15, 0))
        tk.Label(aud_frame, text="MASTER VOLUME", font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg=C_PANEL, width=30, anchor="w").pack(side=tk.LEFT)
        s1 = tk.Scale(aud_frame, from_=0, to=100, orient=tk.HORIZONTAL, bg=C_PANEL, fg=C_GOLD, highlightthickness=0, length=240)
        s1.set(85)
        s1.pack(side=tk.LEFT)

        btn_bar = tk.Frame(box, bg=C_PANEL)
        btn_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(20, 0))
        tk.Button(btn_bar, text="APPLY SETTINGS", font=("Segoe UI", 10, "bold"), bg=C_GOLD, fg=C_BG,
                  relief=tk.FLAT, padx=20, pady=8, cursor="hand2", command=lambda: messagebox.showinfo("Settings", "Graphics & Audio settings successfully applied and saved to GameUserSettings.ini")).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(btn_bar, text="RESTORE DEFAULTS", font=("Segoe UI", 10, "bold"), bg="#1E2738", fg=C_TEXT_MUTED,
                  relief=tk.FLAT, padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT)

    # -------------------------------------------------------------
    # SCREEN 9: DIALOGUE & INTERACTION
    # -------------------------------------------------------------
    def render_dialogue(self, parent):
        canvas = tk.Canvas(parent, bg="#07090E", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)

        w, h = 1280, 750
        # Background Scene (Jamestown Harbor Night)
        canvas.create_rectangle(0, 0, w, h, fill="#060A10", outline="")
        canvas.create_text(w * 0.5, 80, text="INTERACTIVE CONVERSATION SYSTEM", fill=C_TEXT_MUTED, font=("Segoe UI", 11, "bold"))

        # NPC Silhouette / Character
        canvas.create_oval(w * 0.5 - 70, 120, w * 0.5 + 70, 260, fill="#232C3B", outline=C_GOLD, width=2)
        canvas.create_polygon(w * 0.5 - 120, 270, w * 0.5 + 120, 270, w * 0.5 + 90, 480, w * 0.5 - 90, 480, fill="#18202C", outline="")
        canvas.create_text(w * 0.5, 190, text="UNCLE KWAME", fill=C_GOLD, font=("Segoe UI", 10, "bold"))

        # Dialogue Box (Bottom Anchored)
        dlg_y = h - 260
        canvas.create_rectangle(80, dlg_y, w - 80, h - 40, fill="#0D1118", outline=C_BORDER, width=2)
        canvas.create_rectangle(80, dlg_y, 80 + 260, dlg_y + 35, fill=C_GOLD, outline="")
        canvas.create_text(95, dlg_y + 17, text="UNCLE KWAME (STREET LIAISON)", fill=C_BG, font=("Segoe UI", 9, "bold"), anchor="w")

        # Dialogue Speech Text
        speech = (
            "\"Look at you, Kofi. Fresh in Accra and already looking for a path forward. In this city, nobody hands "
            "you respect. You earn it on these streets. Take this package to Osu before the patrol shifts at midnight, "
            "and don't let anyone open it. Do this right, and you'll always have work with me.\""
        )
        canvas.create_text(110, dlg_y + 70, text=speech, fill=C_TEXT, font=("Segoe UI", 11), anchor="nw", width=w - 240)

        # Dialogue Choices
        choices = [
            ("1. \"I'm ready. Consider it delivered.\"", lambda: [self.trigger_notification("MISSION ACCEPTED", "First Delivery contract active!", C_GREEN), self.switch_screen("hud")]),
            ("2. \"What's in the parcel, Kwame? I don't run blind.\"", lambda: messagebox.showinfo("Kwame's Response", "\"Curiosity gets boys in trouble here. Just drive and get paid, Kofi.\"")),
            ("3. \"I need more cash for this kind of risk.\"", lambda: messagebox.showinfo("Kwame's Response", "\"Prove yourself first. Then we talk about bigger Cedis.\"")),
        ]

        ch_frame = tk.Frame(canvas, bg="#0D1118")
        ch_frame.place(x=110, y=dlg_y + 130)

        for text, cmd in choices:
            btn = tk.Button(ch_frame, text=text, font=("Segoe UI", 10, "bold"), bg="#151A24", fg=C_GOLD,
                            activebackground=C_GOLD, activeforeground=C_BG, relief=tk.FLAT, padx=12, pady=5,
                            anchor="w", width=55, cursor="hand2", command=cmd)
            btn.pack(pady=3, fill=tk.X)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#20293A", fg=C_TEXT))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg="#151A24", fg=C_GOLD))

    # -------------------------------------------------------------
    # TICK / ANIMATION LOOP
    # -------------------------------------------------------------
    def animate_loop(self):
        if self.current_screen == "hud":
            self.animate_hud()
        self.after(50, self.animate_loop)


if __name__ == "__main__":
    app = StreetLifeApp()
    app.mainloop()
