"""
STREETLIFE: ACCRA — AAA Open-World UI Simulator (1280x720 Blueprint Edition)
Follows the exact visual design tokens, typography, and layout of all 10 UMG artboards:
  01 Main Menu | 02 Character Creation | 03 HUD On Foot | 04 HUD Driving + Notifications
  05 Pause Menu | 06 World Map | 07 Missions | 08 Inventory | 09 Settings | 10 Dialogue + Confirm
"""

import time
import tkinter as tk
from tkinter import messagebox

# --- DESIGN SYSTEM TOKENS (FROM BLUEPRINT ARTBOARDS) ---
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


def lerp_hex(c1, c2, t):
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}"


class StreetLifeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("STREETLIFE: ACCRA — Game UI (UMG Blueprint)")
        self.geometry("1280x764")
        self.minsize(1100, 720)
        self.configure(bg=C_BASE)

        # Shared Game State
        self.current_screen = "main"
        self.is_paused = False
        self.game_time = "14:20"
        self.game_day = "DAY 3"
        self.cash_ghs = 420.00
        self.district = "OSU · OXFORD STREET"
        self.health = 82
        self.stamina = 64
        self.speed_kmh = 62
        self.gear = 3
        self.fuel_pct = 28

        # Character Creation State
        self.char_name = "KWAME MENSAH"
        self.body_type = "MALE"
        self.skin_idx = 2
        self.outfit_idx = 0

        # Map / Missions / Inventory / Settings / Dialogue State
        self.map_zoom = 1.0
        self.selected_mission_idx = 0
        self.mission_tab = "MAIN"
        self.inv_cat = "PERSONAL"
        self.selected_item_idx = 0
        self.settings_tab = "DISPLAY"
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
        self.show_confirm_dialog = False

        self._build_top_switcher()
        self.stage = tk.Frame(self, bg=C_BASE)
        self.stage.pack(fill=tk.BOTH, expand=True)

        self.bind("<Escape>", lambda e: self.on_escape())
        self.switch_screen("main")

    def _build_top_switcher(self):
        bar = tk.Frame(self, bg="#050507", height=40)
        bar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(bar, text="STREETLIFE: ACCRA  •  10 ARTBOARDS", font=("Segoe UI", 9, "bold"),
                 fg=C_GOLD, bg="#050507").pack(side=tk.LEFT, padx=16)

        nav = tk.Frame(bar, bg="#050507")
        nav.pack(side=tk.RIGHT, padx=12)
        tabs = [
            ("01 MAIN", "main"),
            ("02 CHARACTER", "char"),
            ("03 HUD FOOT", "hud"),
            ("04 HUD DRIVE", "driving"),
            ("05 PAUSE", "pause"),
            ("06 MAP", "map"),
            ("07 MISSIONS", "missions"),
            ("08 INVENTORY", "inventory"),
            ("09 SETTINGS", "settings"),
            ("10 DIALOGUE", "dialogue"),
        ]
        self.tab_btns = {}
        for lbl, key in tabs:
            b = tk.Button(nav, text=lbl, font=("Segoe UI", 7, "bold"), bg="#121216", fg=C_MUTED,
                          activebackground=C_GOLD, activeforeground=C_BASE, relief=tk.FLAT,
                          padx=7, pady=3, cursor="hand2", command=lambda k=key: self.switch_screen(k))
            b.pack(side=tk.LEFT, padx=2, pady=6)
            self.tab_btns[key] = b

    def switch_screen(self, name):
        self.current_screen = name
        self.is_paused = (name == "pause")
        for k, b in self.tab_btns.items():
            b.configure(bg=C_GOLD if k == name else "#121216", fg=C_BASE if k == name else C_MUTED)
        for ch in self.stage.winfo_children():
            ch.destroy()

        renderers = {
            "main": self.render_main_menu,
            "char": self.render_char_creation,
            "hud": self.render_hud_foot,
            "driving": self.render_hud_driving,
            "pause": self.render_pause_menu,
            "map": self.render_world_map,
            "missions": self.render_missions,
            "inventory": self.render_inventory,
            "settings": self.render_settings,
            "dialogue": self.render_dialogue,
        }
        renderers.get(name, self.render_main_menu)(self.stage)

    def on_escape(self):
        if self.current_screen in ("hud", "driving"):
            self.switch_screen("pause")
        elif self.current_screen == "pause":
            self.switch_screen("hud")

    def paint_band_grad(self, c, w, h, stops):
        bands = 24
        for i in range(bands):
            t = i / (bands - 1)
            col = stops[-1][1]
            for j in range(len(stops) - 1):
                t0, c0 = stops[j]
                t1, c1 = stops[j + 1]
                if t0 <= t <= t1:
                    local_t = (t - t0) / max(0.001, (t1 - t0))
                    col = lerp_hex(c0, c1, local_t)
                    break
            c.create_rectangle(0, int(h * i / bands), w, int(h * (i + 1) / bands) + 1, fill=col, outline="")

    # -------------------------------------------------------------
    # 01 MAIN MENU (Main.dc.html)
    # -------------------------------------------------------------
    def render_main_menu(self, parent):
        c = tk.Canvas(parent, bg=C_VOID, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720

        # Sunset Accra sky backdrop
        self.paint_band_grad(c, w, h, [
            (0.0, "#07070C"), (0.34, "#1B1424"), (0.52, "#4A2A2A"),
            (0.66, "#B8652A"), (0.72, "#E9A64B"), (0.73, "#2A1A12"), (1.0, "#0A0809")
        ])

        # Skyline silhouettes & Independence Arch
        for x, y, bw, bh in [(430, 400, 60, 190), (500, 360, 50, 230), (560, 420, 70, 170),
                             (640, 380, 46, 210), (790, 350, 56, 240), (940, 370, 60, 220), (1110, 380, 70, 210)]:
            c.create_rectangle(x, y, x + bw, y + bh, fill="#2A1C26", outline="")

        # Independence Arch monument
        c.create_polygon(706, 470, 706, 322, 754, 322, 754, 470, 742, 470, 742, 345, 718, 345, 718, 470, fill="#33202A", outline="")
        c.create_oval(725, 302, 735, 312, fill=C_GOLD_BRIGHT, outline="")

        # Foreground city & palm & tro-tro silhouette
        c.create_polygon(0, 560, 0, 300, 40, 300, 40, 250, 120, 250, 120, 330, 170, 330, 170, 215, 250, 215, 250, 360, 300, 360, 300, 290, 360, 290, 360, 560, fill="#050507", outline="")
        c.create_rectangle(0, 575, w, h, fill="#050507", outline="")
        c.create_line(0, 580, w, 580, fill=C_GOLD_BRIGHT, width=1)

        # Tro-tro minibus silhouette
        c.create_rectangle(772, 520, 992, 578, fill="#050507", outline="")
        for wx in (786, 824, 862, 900, 938):
            c.create_rectangle(wx, 530, wx + 30, 546, fill="#F2B661", outline="")
        c.create_oval(783, 583, 817, 617, fill="#050507", outline="")
        c.create_oval(958, 583, 992, 617, fill="#050507", outline="")

        # Standing Character Silhouette
        c.create_oval(570, 393, 600, 423, fill="#070709", outline=C_GOLD_BRIGHT, width=1.4)
        c.create_polygon(562, 440, 585, 428, 608, 440, 612, 500, 602, 500, 602, 560, 590, 560, 588, 508, 582, 508, 580, 560, 568, 560, 568, 500, 558, 500,
                         fill="#070709", outline=C_GOLD_BRIGHT, width=1.2)

        # Letterbox Cinema Bars (top & bottom 34px)
        c.create_rectangle(0, 0, w, 34, fill="#000000", outline="")
        c.create_rectangle(0, h - 34, w, h, fill="#000000", outline="")

        # Title Lockup
        c.create_text(72, 86, text="AN OPEN-WORLD CITY-LIFE GAME", fill=C_GOLD, font=("Segoe UI", 10, "bold"), anchor="w")
        c.create_text(72, 138, text="STREETLIFE", fill=C_TEXT, font=("Impact", 54), anchor="w")
        c.create_text(72, 208, text=":   ACCRA", fill=C_GOLD, font=("Impact", 52), anchor="w")
        c.create_line(72, 255, 372, 255, fill=C_GOLD, width=2)
        c.create_text(72, 275, text="YOUR CITY. YOUR STORY. YOUR RULES.", fill=C_MUTED, font=("Segoe UI", 9, "bold"), anchor="w")

        # Main Menu Navigation
        nav = tk.Frame(c, bg="#08080B")
        nav.place(x=72, y=335)
        items = [
            ("NEW GAME", lambda: self.switch_screen("char"), True),
            ("CONTINUE", lambda: self.switch_screen("hud"), False),
            ("LOAD GAME", lambda: self.switch_screen("pause"), False),
            ("SETTINGS", lambda: self.switch_screen("settings"), False),
            ("CREDITS", lambda: messagebox.showinfo("Credits", "STREETLIFE: ACCRA\nUnreal Engine 5 UMG & C++ UI Architecture"), False),
            ("EXIT GAME", lambda: [setattr(self, "show_confirm_dialog", True), self.switch_screen("dialogue")], False),
        ]
        for lbl, cmd, active in items:
            row = tk.Frame(nav, bg=C_GOLD_BG if active else "#0A0A0E", width=290, height=40)
            row.pack(pady=2, fill=tk.X)
            row.pack_propagate(False)
            stripe = tk.Frame(row, bg=C_GOLD if active else "#0A0A0E", width=3)
            stripe.pack(side=tk.LEFT, fill=tk.Y)
            b = tk.Button(row, text=f"  {lbl}", font=("Segoe UI", 11, "bold"),
                          bg=C_GOLD_BG if active else "#0A0A0E", fg=C_TEXT if active else C_MUTED,
                          activebackground=C_GOLD_BG, activeforeground=C_TEXT,
                          relief=tk.FLAT, anchor="w", cursor="hand2", command=cmd)
            b.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Last Save Footer
        c.create_text(72, 622, text="LAST SAVE", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(72, 640, text="Osu · Day 3 · 14:20 · ", fill=C_SUBTLE, font=("Segoe UI", 9), anchor="w")
        c.create_text(192, 640, text="GHS 420", fill=C_GREEN, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_text(72, 668, text="BUILD 0.1.0 · WBP_MainMenu", fill=C_DIM, font=("Segoe UI", 8), anchor="w")
        c.create_text(w - 56, 668, text="[W S] NAVIGATE    [ENTER] SELECT    [ESC] BACK", fill=C_SUBTLE, font=("Segoe UI", 8, "bold"), anchor="e")

    # -------------------------------------------------------------
    # 02 CHARACTER CREATION (CharacterCreation.dc.html)
    # -------------------------------------------------------------
    def render_char_creation(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720

        # Header Bar
        c.create_rectangle(0, 0, w, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="CREATE YOUR CHARACTER", fill=C_TEXT, font=("Impact", 20), anchor="w")
        c.create_text(310, 38, text="STEP 1 OF 2 · WBP_CharacterCreation", fill=C_SUBTLE, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_rectangle(w - 134, 34, w - 94, 37, fill=C_GOLD, outline="")
        c.create_rectangle(w - 88, 34, w - 48, 37, fill="#34343A", outline="")

        # Left Panel: Name & Customise Categories
        c.create_text(48, 112, text="CHARACTER NAME", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        name_ent = tk.Entry(c, font=("Segoe UI", 13, "bold"), bg=C_CARD, fg=C_TEXT, insertbackground=C_GOLD,
                            relief=tk.FLAT, highlightbackground=C_GOLD, highlightthickness=1)
        name_ent.insert(0, self.char_name)
        name_ent.place(x=48, y=126, width=300, height=44)

        c.create_text(48, 198, text="CUSTOMISE", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        cats = [
            ("BODY", "2", True),
            ("SKIN TONE", "6", False),
            ("HAIRSTYLE", "0 · NO ASSETS", False),
            ("CLOTHING", "4", False),
            ("ACCESSORIES", "LOCKED", False),
        ]
        cy = 214
        for label, count, active in cats:
            c.create_rectangle(48, cy, 348, cy + 44, fill=C_ACTIVE if active else C_CARD, outline=C_BORDER)
            if active:
                c.create_rectangle(48, cy, 51, cy + 44, fill=C_GOLD, outline="")
            c.create_text(64, cy + 22, text=label, fill=C_TEXT if active else C_TEXT_SOFT, font=("Segoe UI", 10, "bold"), anchor="w")
            c.create_text(332, cy + 22, text=count, fill=C_DIM if count == "LOCKED" else C_SUBTLE, font=("Segoe UI", 9, "bold"), anchor="e")
            cy += 50

        c.create_text(48, 480, text="Options appear only when matching character\nassets exist. Categories are data-driven\n(DT_CharacterOptions), so new ones can be added.",
                      fill=C_SUBTLE, font=("Segoe UI", 9), anchor="nw")

        # Center 3D Pedestal Stage
        c.create_oval(490, 536, 790, 584, outline=C_GOLD, width=1.5)
        c.create_oval(450, 528, 830, 592, outline="#3E3220", width=1)
        c.create_oval(602, 192, 678, 268, fill="#16161A", outline=C_GOLD_BRIGHT, width=1.5)
        c.create_polygon(576, 310, 640, 276, 704, 310, 712, 430, 692, 434, 684, 560, 650, 560, 644, 450, 636, 450, 630, 560, 596, 560, 588, 434, 568, 430,
                         fill="#16161A", outline=C_GOLD_BRIGHT, width=1.5)
        c.create_text(640, 616, text="DRAG TO ROTATE · SCROLL TO ZOOM", fill=C_SUBTLE, font=("Segoe UI", 8, "bold"))

        # Right Column: Body Type, Skin Tone Swatches, Starting Outfit
        c.create_text(932, 112, text="BODY TYPE", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        for idx, bt in enumerate(["MALE", "FEMALE"]):
            bx = 932 + idx * 154
            is_on = (self.body_type == bt)
            b = tk.Button(c, text=bt, font=("Segoe UI", 10, "bold"), bg=C_GOLD_BG if is_on else C_CARD,
                          fg=C_TEXT if is_on else C_TEXT_SOFT, relief=tk.FLAT,
                          highlightbackground=C_GOLD if is_on else C_BORDER, highlightthickness=1,
                          cursor="hand2", command=lambda v=bt: [setattr(self, "body_type", v), self.switch_screen("char")])
            b.place(x=bx, y=126, width=146, height=44)

        c.create_text(932, 198, text="SKIN TONE", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        tones = ["#F0C8A0", "#C98F5E", "#9A6339", "#7A4A2A", "#4F2F1B", "#2E1B10"]
        for idx, col in enumerate(tones):
            sx = 932 + idx * 51
            b = tk.Button(c, bg=col, relief=tk.FLAT, cursor="hand2",
                          highlightbackground=C_GOLD if self.skin_idx == idx else C_BORDER_HI,
                          highlightthickness=2 if self.skin_idx == idx else 1,
                          command=lambda i=idx: [setattr(self, "skin_idx", i), self.switch_screen("char")])
            b.place(x=sx, y=214, width=44, height=44)

        c.create_text(932, 290, text="STARTING OUTFIT", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        outfits = ["CASUAL · TEE & JEANS", "STREET · HOODIE", "SMART · SHIRT & TROUSERS", "TRADITIONAL · SMOCK"]
        for idx, name in enumerate(outfits):
            oy = 306 + idx * 52
            is_on = (self.outfit_idx == idx)
            b = tk.Button(c, text=f"  {name}" + ("   [SELECTED]" if is_on else ""),
                          font=("Segoe UI", 9, "bold"), anchor="w",
                          bg=C_GOLD_BG if is_on else C_CARD, fg=C_TEXT if is_on else C_TEXT_SOFT,
                          relief=tk.FLAT, highlightbackground=C_GOLD if is_on else C_BORDER, highlightthickness=1,
                          cursor="hand2", command=lambda i=idx: [setattr(self, "outfit_idx", i), self.switch_screen("char")])
            b.place(x=932, y=oy, width=300, height=44)

        # Bottom Footer Bar
        c.create_rectangle(0, h - 80, w, h, fill="#08080A", outline=C_BORDER)
        tk.Button(c, text="BACK", font=("Segoe UI", 10, "bold"), bg=C_BASE, fg=C_TEXT_SOFT,
                  relief=tk.FLAT, highlightbackground=C_BTN_OUTLINE, highlightthickness=1,
                  cursor="hand2", command=lambda: self.switch_screen("main")).place(x=48, y=h - 62, width=180, height=44)
        c.create_text(w / 2, h - 40, text="YOU ARRIVE IN ACCRA WITH GHS 50 AND A PLAN", fill=C_SUBTLE, font=("Segoe UI", 9, "bold"))
        tk.Button(c, text="CONFIRM CHARACTER", font=("Segoe UI", 10, "bold"), bg=C_GOLD, fg=C_BASE,
                  relief=tk.FLAT, cursor="hand2",
                  command=lambda: [setattr(self, "char_name", name_ent.get().strip().upper() or "KWAME MENSAH"), self.switch_screen("hud")]).place(x=w - 308, y=h - 62, width=260, height=44)

    # -------------------------------------------------------------
    # 03 HUD - ON FOOT (HUD.dc.html)
    # -------------------------------------------------------------
    def render_hud_foot(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720

        self.paint_band_grad(c, w, h, [
            (0.0, "#3A4A66"), (0.30, "#8C7A8A"), (0.48, "#E8A65A"), (0.49, "#6B4A3A"), (1.0, "#2A211D")
        ])
        for x, y, bw, bh in [(0, 170, 150, 270), (170, 230, 120, 210), (310, 150, 140, 290),
                             (800, 190, 160, 250), (980, 120, 130, 320), (1130, 200, 150, 240)]:
            c.create_rectangle(x, y, x + bw, y + bh, fill="#4A3A44", outline="")
        c.create_rectangle(0, 440, w, h, fill="#34292A", outline="")
        c.create_polygon(520, 440, 760, 440, 1060, 720, 180, 720, fill="#1E1A1B", outline="")
        # Player & Auntie Efua silhouettes + world diamond marker
        c.create_oval(618, 464, 662, 508, fill="#0C0A0B", outline=C_GOLD_BRIGHT, width=1.4)
        c.create_polygon(606, 522, 640, 504, 674, 522, 682, 640, 660, 640, 654, 720, 626, 720, 620, 640, 598, 640,
                         fill="#0C0A0B", outline=C_GOLD_BRIGHT, width=1.4)
        c.create_polygon(837, 236, 844, 243, 837, 250, 830, 243, fill=C_GOLD, outline="")
        c.create_text(837, 260, text="AUNTIE EFUA", fill=C_TEXT, font=("Segoe UI", 8, "bold"))

        # Top-Left: Mission Tracker
        c.create_rectangle(40, 40, 380, 150, fill="#101015", outline="")
        c.create_rectangle(40, 40, 43, 150, fill=C_GOLD, outline="")
        c.create_text(56, 54, text="MAIN MISSION", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(56, 76, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 16), anchor="w")
        c.create_text(56, 100, text="Collect the package from Auntie Efua's shop.", fill="#E3DED2", font=("Segoe UI", 9), anchor="w")
        c.create_rectangle(56, 124, 270, 128, fill="#2A2A30", outline="")
        c.create_rectangle(56, 124, 128, 128, fill=C_GOLD, outline="")
        c.create_text(282, 126, text="1 / 3", fill=C_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(330, 126, text="240 m", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")

        # Top-Right: Time, Money, District
        c.create_text(w - 102, 52, text=self.game_time, fill=C_TEXT, font=("Impact", 24), anchor="e")
        c.create_text(w - 40, 54, text=self.game_day, fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="e")
        c.create_rectangle(w - 190, 74, w - 40, 114, fill="#0D0D10", outline="#2E2E35")
        c.create_text(w - 176, 94, text="GHS", fill=C_GREEN, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(w - 52, 94, text=f"{self.cash_ghs:,.2f}", fill=C_GREEN, font=("Impact", 17), anchor="e")
        c.create_text(w - 40, 130, text=f"⌖  {self.district}", fill=C_TEXT, font=("Segoe UI", 8, "bold"), anchor="e")

        # Center Contextual Interaction Prompt [E] TALK
        c.create_rectangle(515, 558, 765, 614, fill="#0D0D10", outline=C_GOLD, tags="talk_btn")
        c.create_rectangle(527, 568, 563, 604, fill=C_GOLD, outline="", tags="talk_btn")
        c.create_text(545, 586, text="E", fill=C_BASE, font=("Impact", 14), tags="talk_btn")
        c.create_text(578, 578, text="TALK", fill=C_TEXT, font=("Segoe UI", 10, "bold"), anchor="w", tags="talk_btn")
        c.create_text(578, 595, text="AUNTIE EFUA · SHOP OWNER", fill=C_SUBTLE, font=("Segoe UI", 8), anchor="w", tags="talk_btn")
        c.tag_bind("talk_btn", "<Button-1>", lambda e: self.switch_screen("dialogue"))

        # Bottom-Left: 200px Circular Minimap
        self._draw_minimap(c, 140, h - 140)
        c.create_text(140, h - 22, text="OXFORD ST · ↗ 240 m", fill=C_MUTED, font=("Segoe UI", 8, "bold"))

        # Bottom-Right: Health & Stamina Bars
        c.create_text(w - 340, h - 72, text="HEALTH", fill=C_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_rectangle(w - 270, h - 78, w - 76, h - 66, fill="#222228", outline="#3A3A42")
        c.create_rectangle(w - 270, h - 78, w - 270 + int(194 * (self.health / 100.0)), h - 66, fill=C_RED, outline="")
        c.create_text(w - 40, h - 72, text=str(self.health), fill=C_TEXT, font=("Impact", 11), anchor="e")

        c.create_text(w - 340, h - 48, text="STAMINA", fill=C_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_rectangle(w - 270, h - 52, w - 76, h - 44, fill="#222228", outline="")
        c.create_rectangle(w - 270, h - 52, w - 270 + int(194 * (self.stamina / 100.0)), h - 44, fill=C_GOLD, outline="")
        c.create_text(w - 40, h - 48, text=str(self.stamina), fill=C_TEXT, font=("Impact", 11), anchor="e")

    def _draw_minimap(self, c, mx, my):
        r = 92
        c.create_oval(mx - r - 4, my - r - 4, mx + r + 4, my + r + 4, fill="#0E0E11", outline=C_GOLD, width=2)
        c.create_oval(mx - r, my - r, mx + r, my + r, fill="#16161A", outline="")
        c.create_line(mx - 80, my - 25, mx + 80, my + 20, fill="#34343C", width=8)
        c.create_line(mx - 25, my - 80, mx - 5, my + 80, fill="#34343C", width=8)
        c.create_line(mx + 42, my - 76, mx + 25, my + 76, fill="#34343C", width=8)
        c.create_line(mx + 18, my, mx + 18, my - 42, fill=C_GOLD, width=2, dash=(3, 3))
        c.create_polygon(mx + 18, my - 56, mx + 27, my - 46, mx + 18, my - 36, mx + 9, my - 46, fill=C_GOLD, outline="")
        c.create_oval(mx + 62, my + 6, mx + 72, my + 16, fill=C_GREEN, outline="")
        c.create_polygon(mx, my - 12, mx + 10, my + 12, mx, my + 6, mx - 10, my + 12, fill=C_TEXT, outline=C_BASE)
        c.create_text(mx, my - r + 14, text="N", fill=C_GOLD, font=("Impact", 10))

    # -------------------------------------------------------------
    # 04 HUD - DRIVING + NOTIFICATIONS (HUDDriving.dc.html)
    # -------------------------------------------------------------
    def render_hud_driving(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720

        self.paint_band_grad(c, w, h, [
            (0.0, "#1A1830"), (0.34, "#5B3A4C"), (0.47, "#E08A48"), (0.48, "#2A1F1D"), (1.0, "#17120F")
        ])
        c.create_polygon(590, 456, 690, 456, 1100, 720, 180, 720, fill="#201B1C", outline="")
        c.create_line(640, 466, 640, 690, fill="#E9C77A", width=5, dash=(24, 24))
        # Car rear silhouette
        c.create_polygon(520, 540, 560, 502, 720, 502, 760, 540, 768, 600, 512, 600, fill="#0B0A0B", outline="")
        c.create_rectangle(532, 560, 570, 574, fill=C_RED, outline="")
        c.create_rectangle(710, 560, 748, 574, fill=C_RED, outline="")

        # Top-Left & Top-Right
        c.create_rectangle(40, 40, 380, 150, fill="#101015", outline="")
        c.create_rectangle(40, 40, 43, 150, fill=C_GOLD, outline="")
        c.create_text(56, 54, text="MAIN MISSION", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(56, 76, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 16), anchor="w")
        c.create_text(56, 100, text="Deliver the package to Labadi Beach Hotel.", fill="#E3DED2", font=("Segoe UI", 9), anchor="w")
        c.create_text(330, 126, text="1.2 km", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")

        c.create_text(w - 102, 52, text="18:42", fill=C_TEXT, font=("Impact", 24), anchor="e")
        c.create_text(w - 40, 54, text="DAY 3", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="e")
        c.create_rectangle(w - 190, 74, w - 40, 114, fill="#0D0D10", outline="#2E2E35")
        c.create_text(w - 52, 94, text="GHS 570.00", fill=C_GREEN, font=("Impact", 16), anchor="e")
        c.create_text(w - 40, 130, text="LABADI · BEACH ROAD", fill=C_TEXT, font=("Segoe UI", 8, "bold"), anchor="e")

        # Top-Center Notification Stack
        c.create_rectangle(430, 34, 850, 96, fill="#0B0B0E", outline=C_GOLD, width=2)
        c.create_text(470, 52, text="MISSION COMPLETED", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(470, 74, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 15), anchor="w")
        c.create_text(834, 65, text="+ GHS 150", fill=C_GREEN, font=("Impact", 14), anchor="e")

        c.create_rectangle(430, 104, 850, 146, fill="#0D0D10", outline="#2E2E35")
        c.create_rectangle(442, 112, 448, 138, fill=C_GREEN, outline="")
        c.create_text(460, 125, text="MONEY RECEIVED", fill=C_TEXT, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_text(834, 125, text="+ GHS 150.00", fill=C_GREEN, font=("Impact", 13), anchor="e")

        c.create_rectangle(430, 154, 850, 198, fill="#0D0D10", outline="#2E2E35")
        c.create_rectangle(442, 162, 448, 190, fill=C_GOLD, outline="")
        c.create_text(460, 168, text="NEW LOCATION DISCOVERED", fill=C_GOLD, font=("Segoe UI", 7, "bold"), anchor="w")
        c.create_text(460, 184, text="Labadi Beach", fill=C_TEXT, font=("Segoe UI", 9), anchor="w")

        # Left Feed Notifications
        for ny, tag_col, lbl, val in [
            (232, C_MUTED, "ITEM COLLECTED", "Sealed Package × 1"),
            (290, C_GOLD, "NEW VEHICLE UNLOCKED", "Okada Courier Bike"),
        ]:
            c.create_rectangle(40, ny, 340, ny + 48, fill="#0D0D10", outline="#2E2E35")
            c.create_rectangle(52, ny + 10, 58, ny + 38, fill=tag_col, outline="")
            c.create_text(70, ny + 16, text=lbl, fill=tag_col, font=("Segoe UI", 7, "bold"), anchor="w")
            c.create_text(70, ny + 33, text=val, fill=C_TEXT, font=("Segoe UI", 9), anchor="w")

        # Bottom-Left Minimap + Bottom-Right Speedometer
        self._draw_minimap(c, 140, h - 140)
        c.create_rectangle(w - 380, h - 196, w - 40, h - 40, fill="#0D0D10", outline="#2E2E35")
        c.create_text(w - 360, h - 144, text=str(self.speed_kmh), fill=C_TEXT, font=("Impact", 46), anchor="w")
        c.create_text(w - 275, h - 128, text="KM/H", fill=C_MUTED, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_rectangle(w - 104, h - 176, w - 60, h - 132, fill=C_BASE, outline=C_GOLD)
        c.create_text(w - 82, h - 154, text=str(self.gear), fill=C_GOLD, font=("Impact", 18))

        # 10-segment RPM bar
        for i in range(10):
            sx = w - 360 + i * 30
            c.create_rectangle(sx, h - 104, sx + 27, h - 98, fill=C_GOLD if i < 6 else "#2C2C34", outline="")

        c.create_text(w - 360, h - 78, text="FUEL", fill=C_MUTED, font=("Segoe UI", 7, "bold"), anchor="w")
        c.create_rectangle(w - 306, h - 81, w - 100, h - 75, fill="#222228", outline="")
        c.create_rectangle(w - 306, h - 81, w - 245, h - 75, fill=C_RED, outline="")
        c.create_text(w - 60, h - 78, text="LOW", fill=C_RED, font=("Impact", 10), anchor="e")

        c.create_text(w - 360, h - 58, text="HEALTH", fill=C_MUTED, font=("Segoe UI", 7, "bold"), anchor="w")
        c.create_rectangle(w - 306, h - 61, w - 60, h - 55, fill="#222228", outline="")
        c.create_rectangle(w - 306, h - 61, w - 105, h - 55, fill=C_RED, outline="")

    # -------------------------------------------------------------
    # 05 PAUSE MENU (PauseMenu.dc.html)
    # -------------------------------------------------------------
    def render_pause_menu(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720
        c.create_text(72, 68, text="GAME PAUSED", fill=C_GOLD, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_text(72, 114, text="STREETLIFE", fill=C_TEXT, font=("Impact", 40), anchor="w")
        c.create_text(72, 158, text=":   ACCRA", fill=C_GOLD, font=("Segoe UI", 14, "bold"), anchor="w")

        nav = tk.Frame(c, bg=C_BASE)
        nav.place(x=72, y=224)
        for lbl, key, kb in [
            ("RESUME GAME", "hud", "ESC"),
            ("MAP", "map", "M"),
            ("MISSIONS", "missions", "J"),
            ("CHARACTER", "char", "C"),
            ("INVENTORY", "inventory", "I"),
            ("SETTINGS", "settings", ""),
            ("SAVE GAME", "dialogue", ""),
            ("RETURN TO MAIN MENU", "main", ""),
        ]:
            row = tk.Frame(nav, bg=C_GOLD_BG if key == "hud" else C_BASE, width=340, height=44)
            row.pack(pady=2, fill=tk.X)
            row.pack_propagate(False)
            tk.Frame(row, bg=C_GOLD if key == "hud" else C_BASE, width=3).pack(side=tk.LEFT, fill=tk.Y)
            b = tk.Button(row, text=f"  {lbl}", font=("Segoe UI", 11, "bold"),
                          bg=C_GOLD_BG if key == "hud" else C_BASE, fg=C_TEXT if key == "hud" else C_MUTED,
                          relief=tk.FLAT, anchor="w", cursor="hand2", command=lambda k=key: self.switch_screen(k))
            b.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            if kb:
                tk.Label(row, text=kb, font=("Segoe UI", 8, "bold"), fg=C_DIM,
                         bg=C_GOLD_BG if key == "hud" else C_BASE, padx=12).pack(side=tk.RIGHT)

        # Right Column: 3 Summary Cards
        c.create_rectangle(760, 64, 1200, 290, fill=C_PANEL, outline=C_BORDER)
        c.create_rectangle(760, 64, 1200, 66, fill=C_GOLD, outline="")
        c.create_text(784, 88, text="PLAYER", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_rectangle(784, 108, 848, 172, fill=C_ACTIVE, outline=C_BORDER_HI)
        c.create_text(816, 140, text="KM", fill=C_GOLD, font=("Impact", 18))
        c.create_text(864, 128, text=self.char_name, fill=C_TEXT, font=("Impact", 18), anchor="w")
        c.create_text(864, 154, text="Reputation: Newcomer · Level 2", fill=C_SUBTLE, font=("Segoe UI", 9), anchor="w")
        for idx, (k, v, vc) in enumerate([("CASH", "GHS 420", C_GREEN), ("PLAYTIME", "03:12", C_TEXT), ("DISCOVERED", "12%", C_TEXT)]):
            bx = 784 + idx * 134
            c.create_rectangle(bx, 194, bx + 124, 266, fill=C_CARD, outline="")
            c.create_text(bx + 12, 212, text=k, fill=C_SUBTLE, font=("Segoe UI", 7, "bold"), anchor="w")
            c.create_text(bx + 12, 242, text=v, fill=vc, font=("Impact", 14), anchor="w")

        c.create_rectangle(760, 306, 1200, 444, fill=C_PANEL, outline=C_BORDER)
        c.create_text(784, 328, text="ACTIVE MISSION", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(784, 356, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 15), anchor="w")
        c.create_text(784, 388, text="Collect a package from the local shop and deliver it\nto the designated destination.", fill=C_MUTED, font=("Segoe UI", 9), anchor="w")
        c.create_rectangle(784, 420, 1176, 424, fill="#2A2A30", outline="")
        c.create_rectangle(784, 420, 914, 424, fill=C_GOLD, outline="")

        c.create_rectangle(760, 460, 1200, 534, fill=C_PANEL, outline=C_BORDER)
        c.create_text(784, 482, text="SAVE SLOT 1", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(784, 508, text="Osu · Day 3 · 14:20", fill=C_SUBTLE, font=("Segoe UI", 9), anchor="w")
        c.create_text(1176, 496, text="AUTOSAVED", fill=C_GREEN, font=("Segoe UI", 9, "bold"), anchor="e")

    # -------------------------------------------------------------
    # 06 WORLD MAP (WorldMap.dc.html)
    # -------------------------------------------------------------
    def render_world_map(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720
        c.create_rectangle(0, 0, w, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="WORLD MAP", fill=C_TEXT, font=("Impact", 20), anchor="w")
        c.create_text(185, 38, text="ACCRA · 12% DISCOVERED", fill=C_SUBTLE, font=("Segoe UI", 8, "bold"), anchor="w")

        mc = tk.Canvas(c, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1)
        mc.place(x=48, y=96, width=860, height=580)
        mc.create_polygon(0, 465, 240, 455, 520, 460, 860, 448, 860, 580, 0, 580, fill="#0C1620", outline="#2A4560", width=2)
        mc.create_text(430, 535, text="GULF OF GUINEA", fill="#2A4560", font=("Impact", 14))
        for rx1, ry1, rx2, ry2 in [(300, 40, 350, 420), (560, 50, 600, 410), (40, 250, 820, 250), (50, 440, 810, 430)]:
            mc.create_line(rx1, ry1, rx2, ry2, fill="#4A4A54", width=5)
        mc.create_line(330, 220, 330, 260, 470, 300, 580, 230, fill=C_GOLD, width=3, dash=(7, 5))
        for name, x, y, col in [
            ("JAMESTOWN", 180, 355, C_SUBTLE),
            ("OSU", 430, 330, C_SUBTLE),
            ("LABADI", 670, 340, C_SUBTLE),
            ("KANESHIE · LOCKED", 160, 145, "#5A564D"),
            ("MADINA · LOCKED", 660, 145, "#5A564D"),
            ("AIRPORT RES.", 430, 140, C_SUBTLE),
        ]:
            mc.create_text(x, y, text=name, fill=col, font=("Impact", 12))
        mc.create_polygon(470, 290, 482, 304, 470, 318, 458, 304, fill=C_GOLD, outline="")
        mc.create_text(485, 278, text="FIRST DELIVERY", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        mc.create_polygon(442, 288, 451, 312, 442, 306, 433, 312, fill=C_TEXT, outline=C_BASE)

        # Right Info + Legend
        c.create_rectangle(940, 96, 1232, 246, fill=C_PANEL, outline=C_BORDER)
        c.create_rectangle(940, 96, 1232, 98, fill=C_GOLD, outline="")
        c.create_text(958, 118, text="SELECTED", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(958, 144, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 15), anchor="w")
        c.create_text(958, 172, text="Osu · Delivery point. Reward GHS 150", fill=C_MUTED, font=("Segoe UI", 9), anchor="w")
        tk.Button(c, text="SET WAYPOINT", font=("Segoe UI", 9, "bold"), bg=C_GOLD, fg=C_BASE, relief=tk.FLAT,
                  cursor="hand2", command=lambda: self.switch_screen("hud")).place(x=958, y=194, width=256, height=38)

        c.create_rectangle(940, 258, 1232, 450, fill=C_PANEL, outline=C_BORDER)
        c.create_text(958, 280, text="LEGEND", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        legend = [("▲ You", C_TEXT), ("◆ Mission", C_GOLD), ("● Shop", C_GREEN), ("⌂ Safe house", C_TEXT),
                  ("■ Vehicle", C_BLUE), ("★ Landmark", C_GOLD), ("▨ Locked area", C_SUBTLE), ("--- Route", C_GOLD)]
        for idx, (txt, col) in enumerate(legend):
            lx = 958 + (idx % 2) * 134
            ly = 310 + (idx // 2) * 28
            c.create_text(lx, ly, text=txt, fill=col, font=("Segoe UI", 9, "bold"), anchor="w")

        c.create_rectangle(940, 462, 1232, 540, fill=C_PANEL, outline=C_BORDER)
        c.create_text(958, 484, text="WBP_WorldMap reads markers from\nDT_MapMarkers and a render-target texture.", fill=C_SUBTLE, font=("Segoe UI", 9), anchor="nw")

    # -------------------------------------------------------------
    # 07 MISSIONS (Missions.dc.html)
    # -------------------------------------------------------------
    def render_missions(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720
        c.create_rectangle(0, 0, w, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="MISSIONS", fill=C_TEXT, font=("Impact", 20), anchor="w")

        for i, t in enumerate(["MAIN", "SIDE", "AVAILABLE", "DONE"]):
            tx = 48 + i * 101
            on = (t == self.mission_tab)
            tk.Button(c, text=t, font=("Segoe UI", 9, "bold"), bg=C_GOLD if on else C_CARD,
                      fg=C_BASE if on else C_MUTED, relief=tk.FLAT, cursor="hand2",
                      command=lambda v=t: [setattr(self, "mission_tab", v), self.switch_screen("missions")]).place(x=tx, y=96, width=97, height=38)

        missions = [
            ("ACTIVE · TRACKED", "FIRST DELIVERY", "Osu · 1 of 3 objectives", "GHS 150", True),
            ("AVAILABLE", "THE RIGHT CONNECTION", "Jamestown · Requires Level 2", "GHS 300", False),
            ("LOCKED", "A PLACE OF YOUR OWN", "Complete \"The Right Connection\"", "GHS ???", False),
            ("COMPLETED", "ARRIVAL AT KOTOKA", "Kotoka · Finished", "GHS 50", False),
        ]
        for idx, (st, title, sub, rew, active) in enumerate(missions):
            my = 148 + idx * 96
            c.create_rectangle(48, my, 448, my + 84, fill=C_GOLD_BG if active else C_PANEL, outline=C_GOLD if active else C_BORDER)
            c.create_text(64, my + 18, text=st, fill=C_GOLD if active else C_SUBTLE, font=("Segoe UI", 8, "bold"), anchor="w")
            c.create_text(432, my + 18, text=rew, fill=C_GREEN if "GHS ?" not in rew else C_SUBTLE, font=("Impact", 11), anchor="e")
            c.create_text(64, my + 44, text=title, fill=C_TEXT, font=("Impact", 14), anchor="w")
            c.create_text(64, my + 66, text=sub, fill=C_MUTED, font=("Segoe UI", 9), anchor="w")

        # Detail Panel
        c.create_rectangle(480, 96, 1232, 636, fill=C_PANEL, outline=C_BORDER)
        c.create_rectangle(480, 96, 1232, 98, fill=C_GOLD, outline="")
        c.create_text(516, 126, text="MAIN MISSION · CHAPTER 1", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(516, 168, text="FIRST DELIVERY", fill=C_TEXT, font=("Impact", 32), anchor="w")
        c.create_text(1196, 126, text="REWARD", fill=C_SUBTLE, font=("Segoe UI", 8, "bold"), anchor="e")
        c.create_text(1196, 162, text="GHS 150", fill=C_GREEN, font=("Impact", 24), anchor="e")
        c.create_text(516, 224, text="Auntie Efua needs a package at a customer's place across Osu before dark.\nFast, honest couriers earn trust in this city, and trust opens doors.",
                      fill=C_TEXT_SOFT, font=("Segoe UI", 11), anchor="w")
        c.create_text(516, 290, text="OBJECTIVES", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        for idx, (obj, active) in enumerate([
            ("Collect the package from Auntie Efua's shop", True),
            ("Travel to the delivery address in Osu", False),
            ("Hand over the package to the customer", False),
        ]):
            oy = 312 + idx * 54
            c.create_rectangle(516, oy, 1196, oy + 44, fill="#16161B", outline="")
            c.create_rectangle(516, oy, 519, oy + 44, fill=C_GOLD if active else "#34343A", outline="")
            c.create_text(544, oy + 22, text=obj, fill=C_TEXT if active else C_SUBTLE, font=("Segoe UI", 10), anchor="w")
            if active:
                c.create_text(1180, oy + 22, text="ACTIVE", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="e")

        tk.Button(c, text="TRACK MISSION", font=("Segoe UI", 10, "bold"), bg=C_GOLD, fg=C_BASE, relief=tk.FLAT,
                  cursor="hand2", command=lambda: self.switch_screen("hud")).place(x=516, y=560, width=220, height=46)
        tk.Button(c, text="SHOW ON MAP", font=("Segoe UI", 10, "bold"), bg=C_PANEL, fg=C_TEXT_SOFT, relief=tk.FLAT,
                  highlightbackground=C_BTN_OUTLINE, highlightthickness=1, cursor="hand2",
                  command=lambda: self.switch_screen("map")).place(x=748, y=560, width=190, height=46)

        # Bottom New Mission Available Banner
        c.create_rectangle(480, 650, 1232, 696, fill=C_VOID, outline=C_GOLD)
        c.create_text(508, 673, text="◆  NEW MISSION AVAILABLE    THE RIGHT CONNECTION", fill=C_GOLD, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_text(1212, 673, text="JAMESTOWN", fill=C_SUBTLE, font=("Segoe UI", 8, "bold"), anchor="e")

    # -------------------------------------------------------------
    # 08 INVENTORY (Inventory.dc.html)
    # -------------------------------------------------------------
    def render_inventory(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720
        c.create_rectangle(0, 0, w, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="INVENTORY", fill=C_TEXT, font=("Impact", 20), anchor="w")
        c.create_text(w - 220, 36, text="WEIGHT  6.4 / 20 KG", fill=C_SUBTLE, font=("Segoe UI", 9, "bold"), anchor="e")
        c.create_rectangle(w - 190, 16, w - 48, 56, fill=C_CARD, outline=C_BORDER)
        c.create_text(w - 119, 36, text="GHS 420.00", fill=C_GREEN, font=("Impact", 14))

        for idx, (cat, cnt) in enumerate([("PERSONAL", "4"), ("CONSUMABLES", "5"), ("TOOLS", "1"), ("DOCUMENTS", "2"), ("MISC", "0")]):
            cy = 96 + idx * 50
            on = (cat == self.inv_cat)
            c.create_rectangle(48, cy, 248, cy + 44, fill=C_GOLD_BG if on else C_BASE, outline="")
            if on:
                c.create_rectangle(48, cy, 50, cy + 44, fill=C_GOLD, outline="")
            c.create_text(64, cy + 22, text=cat, fill=C_TEXT if on else C_SUBTLE, font=("Impact", 11), anchor="w")
            c.create_text(234, cy + 22, text=cnt, fill=C_GOLD if on else C_SUBTLE, font=("Segoe UI", 9, "bold"), anchor="e")

        c.create_text(280, 108, text="PERSONAL ITEMS", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        tiles = [("PARCEL", "1"), ("PHONE", "1"), ("CASH", "420"), ("WATCH", "1")] + [("", "")] * 11
        for idx, (name, qty) in enumerate(tiles):
            r, col_i = idx // 5, idx % 5
            tx = 280 + col_i * 110
            ty = 132 + r * 110
            sel = (idx == self.selected_item_idx)
            c.create_rectangle(tx, ty, tx + 100, ty + 100, fill=C_ACTIVE if sel else C_CARD,
                               outline=C_GOLD if sel else C_BORDER, width=2 if sel else 1)
            if name:
                c.create_text(tx + 50, ty + 46, text=name, fill=C_GOLD if sel else C_MUTED, font=("Segoe UI", 9, "bold"))
                c.create_text(tx + 90, ty + 88, text=qty, fill=C_GREEN if name == "CASH" else C_TEXT, font=("Impact", 10), anchor="e")

        # Detail Panel
        c.create_rectangle(852, 96, 1232, 656, fill=C_PANEL, outline=C_BORDER)
        c.create_rectangle(852, 96, 1232, 98, fill=C_GOLD, outline="")
        c.create_rectangle(880, 124, 976, 220, fill=C_ACTIVE, outline=C_BORDER_HI)
        c.create_text(928, 172, text="PARCEL", fill=C_GOLD, font=("Impact", 14))
        c.create_text(880, 246, text="PERSONAL · QUEST ITEM", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(880, 276, text="SEALED PACKAGE", fill=C_TEXT, font=("Impact", 20), anchor="w")
        c.create_text(880, 314, text="A small, taped parcel from Auntie Efua's\nshop. Deliver it intact.", fill=C_TEXT_SOFT, font=("Segoe UI", 10), anchor="w")
        for idx, (k, v) in enumerate([("QUANTITY", "1"), ("WEIGHT", "0.8 KG"), ("VALUE", "—")]):
            vx = 880 + idx * 100
            c.create_text(vx, 376, text=k, fill=C_SUBTLE, font=("Segoe UI", 7, "bold"), anchor="w")
            c.create_text(vx, 400, text=v, fill=C_TEXT, font=("Impact", 14), anchor="w")
        tk.Button(c, text="USE · NOT USABLE", font=("Segoe UI", 9, "bold"), bg=C_BORDER, fg=C_DIM, relief=tk.FLAT).place(x=880, y=528, width=324, height=44)
        tk.Button(c, text="DROP", font=("Segoe UI", 9, "bold"), bg=C_PANEL, fg=C_TEXT_SOFT, relief=tk.FLAT,
                  highlightbackground=C_BTN_OUTLINE, highlightthickness=1).place(x=880, y=582, width=324, height=44)

    # -------------------------------------------------------------
    # 09 SETTINGS (Settings.dc.html)
    # -------------------------------------------------------------
    def render_settings(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720
        c.create_rectangle(0, 0, w, 72, fill=C_BASE, outline=C_BORDER)
        c.create_text(48, 36, text="SETTINGS", fill=C_TEXT, font=("Impact", 20), anchor="w")

        c.create_text(48, 102, text="DISPLAY", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        left_rows = ["Resolution", "Window mode", "VSync", "Brightness", "Overall quality", "Texture quality", "Shadow quality", "Anti-aliasing", "View distance"]
        for idx, lbl in enumerate(left_rows):
            ry = 122 + idx * 54
            val = self.settings_state[lbl]
            c.create_rectangle(48, ry, 608, ry + 48, fill=C_PANEL, outline="#1E1E24")
            c.create_text(66, ry + 24, text=lbl, fill=C_TEXT_SOFT, font=("Segoe UI", 10), anchor="w")
            disp = ("ON" if val else "OFF") if isinstance(val, bool) else str(val)
            c.create_text(590, ry + 24, text=disp, fill=C_GOLD if val is True else C_TEXT, font=("Segoe UI", 10, "bold"), anchor="e")

        c.create_text(640, 102, text="GRAPHICS · AUDIO · GAMEPLAY", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        right_rows = ["Master volume", "Music volume", "Sound effects volume", "Dialogue volume", "Mouse sensitivity", "Camera sensitivity", "Invert camera Y", "Subtitles"]
        for idx, lbl in enumerate(right_rows):
            ry = 122 + idx * 52
            val = self.settings_state[lbl]
            c.create_rectangle(640, ry, 1232, ry + 44, fill=C_PANEL, outline="#1E1E24")
            c.create_text(658, ry + 22, text=lbl, fill=C_TEXT_SOFT, font=("Segoe UI", 10), anchor="w")
            if isinstance(val, int):
                c.create_rectangle(960, ry + 20, 1140, ry + 24, fill="#2A2A30", outline="")
                c.create_rectangle(960, ry + 20, 960 + int(180 * val / 100), ry + 24, fill=C_GOLD, outline="")
                c.create_text(1210, ry + 22, text=str(val), fill=C_TEXT, font=("Impact", 11), anchor="e")
            else:
                c.create_text(1210, ry + 22, text="ON" if val else "OFF", fill=C_GOLD if val else C_SUBTLE, font=("Segoe UI", 9, "bold"), anchor="e")

        c.create_rectangle(0, h - 72, w, h, fill="#08080A", outline=C_BORDER)
        c.create_text(48, h - 36, text="Bound to UGameUserSettings · saved to GameUserSettings.ini on Apply", fill=C_SUBTLE, font=("Segoe UI", 9), anchor="w")
        tk.Button(c, text="DEFAULTS", font=("Segoe UI", 9, "bold"), bg=C_BASE, fg=C_TEXT_SOFT, relief=tk.FLAT,
                  highlightbackground=C_BTN_OUTLINE, highlightthickness=1).place(x=w - 380, y=h - 56, width=150, height=40)
        tk.Button(c, text="APPLY", font=("Segoe UI", 9, "bold"), bg=C_GOLD, fg=C_BASE, relief=tk.FLAT,
                  cursor="hand2", command=lambda: messagebox.showinfo("Settings Applied", "Saved to GameUserSettings.ini")).place(x=w - 220, y=h - 56, width=172, height=40)

    # -------------------------------------------------------------
    # 10 DIALOGUE + CONFIRMATION DIALOG (Dialogue.dc.html)
    # -------------------------------------------------------------
    def render_dialogue(self, parent):
        c = tk.Canvas(parent, bg=C_BASE, highlightthickness=0)
        c.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 720
        self.paint_band_grad(c, w, h, [(0.0, "#3A4A66"), (0.30, "#8C7A8A"), (0.46, "#E8A65A"), (0.47, "#6B4A3A"), (1.0, "#2A211D")])
        c.create_rectangle(0, 450, w, h, fill="#2E2423", outline="")
        c.create_oval(716, 144, 804, 232, fill="#0C0A0B", outline=C_GOLD_BRIGHT, width=1.6)
        c.create_polygon(690, 262, 760, 226, 830, 262, 852, 420, 822, 426, 812, 540, 706, 540, 698, 426, 668, 420, fill="#0C0A0B", outline=C_GOLD_BRIGHT, width=1.4)
        c.create_rectangle(0, 0, w, 34, fill="#000000", outline="")

        # Dialogue Box
        c.create_rectangle(120, 386, 240, 506, fill=C_ACTIVE, outline=C_GOLD, width=2)
        c.create_text(180, 446, text="EF", fill=C_GOLD, font=("Impact", 28))
        c.create_rectangle(248, 434, 520, 506, fill=C_VOID, outline=C_BORDER)
        c.create_text(270, 458, text="AUNTIE EFUA", fill=C_TEXT, font=("Impact", 16), anchor="w")
        c.create_text(270, 484, text="SHOP OWNER · OSU", fill=C_GOLD, font=("Segoe UI", 8, "bold"), anchor="w")

        c.create_rectangle(120, 506, 1160, 682, fill=C_VOID, outline=C_BORDER)
        c.create_rectangle(120, 506, 1160, 508, fill=C_GOLD, outline="")
        c.create_text(148, 534, text="Ah, Kwame! You look like someone who walks fast and thinks faster. I have a parcel that must reach Osu before dark. Can you carry it?",
                      fill=C_TEXT, font=("Segoe UI", 11), anchor="w")

        for idx, (txt, tag, cmd) in enumerate([
            ("1   I'll take it. Where is it going?", "ACCEPT MISSION", lambda: self.switch_screen("driving")),
            ("2   What's in it, and what do I get?", "", lambda: messagebox.showinfo("Auntie Efua", "It's fragile electronics. You earn GHS 150 on safe delivery.")),
            ("3   Not today, Auntie.", "LEAVE", lambda: self.switch_screen("hud")),
        ]):
            cy = 564 + idx * 36
            b = tk.Button(c, text=f"  {txt}", font=("Segoe UI", 9, "bold"), anchor="w",
                          bg=C_GOLD_BG if idx == 0 else C_CARD, fg=C_TEXT if idx == 0 else C_TEXT_SOFT,
                          relief=tk.FLAT, cursor="hand2", command=cmd)
            b.place(x=148, y=cy, width=984, height=32)

        # WBP_ConfirmationDialog card (top-left as in Dialogue.dc.html)
        c.create_rectangle(48, 64, 448, 252, fill="#0E0E12", outline=C_BORDER_HI)
        c.create_rectangle(48, 64, 448, 66, fill=C_RED, outline="")
        c.create_text(76, 86, text="WBP_ConfirmationDialog", fill=C_RED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(76, 118, text="EXIT GAME?", fill=C_TEXT, font=("Impact", 18), anchor="w")
        c.create_text(76, 150, text="Unsaved progress since your last save will be lost.", fill=C_MUTED, font=("Segoe UI", 9), anchor="w")
        tk.Button(c, text="CANCEL", font=("Segoe UI", 9, "bold"), bg="#0E0E12", fg=C_TEXT_SOFT, relief=tk.FLAT,
                  highlightbackground=C_BTN_OUTLINE, highlightthickness=1, cursor="hand2",
                  command=lambda: self.switch_screen("main")).place(x=76, y=184, width=165, height=42)
        tk.Button(c, text="EXIT", font=("Segoe UI", 9, "bold"), bg=C_RED, fg=C_TEXT, relief=tk.FLAT,
                  cursor="hand2", command=self.destroy).place(x=255, y=184, width=165, height=42)


if __name__ == "__main__":
    app = StreetLifeApp()
    app.mainloop()
