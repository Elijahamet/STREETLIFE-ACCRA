"""
STREETLIFE: ACCRA - AAA Open-World Game UI Interactive Runtime Player
Reflects the complete Unreal Engine 5 UMG 12-Widget Architecture:
  WBP_MainMenu, WBP_NewGame, WBP_CharacterCreation, WBP_GameHUD, WBP_PauseMenu,
  WBP_WorldMap, WBP_MissionScreen, WBP_Inventory, WBP_Settings,
  WBP_Dialogue, WBP_Notification, WBP_ConfirmationDialog.
"""

import math
import time
import random
import tkinter as tk
from tkinter import ttk, messagebox

# --- AAA STREETLIFE: ACCRA VISUAL DESIGN SYSTEM ---
C_BG = "#08090B"          # Deep charcoal near-black
C_PANEL = "#121418"       # Primary dark glass backing
C_CARD = "#1B1E24"        # Elevated card surface
C_BORDER = "#2D323E"      # Crisp 1px slate border
C_GOLD = "#E5A93C"        # Warm Accra gold accent
C_GOLD_SOFT = "#F5C25D"   # Hover / highlight gold
C_TEXT = "#F3F4F6"        # Crisp off-white text
C_MUTED = "#9CA3AF"       # Muted grey secondary text
C_RED = "#DC2626"         # Restrained red warning / health
C_RED_LIGHT = "#EF4444"
C_GREEN = "#10B981"       # Restrained emerald for GHS & success
C_BLUE = "#38BDF8"        # Subtle hydration / waypoint accent
C_AMBER = "#D97706"       # Subtle sustenance accent


def lerp_hex(c1, c2, t):
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}"


def draw_rounded_rect(canvas, x1, y1, x2, y2, r=10, **kwargs):
    pts = [
        x1 + r, y1, x2 - r, y1,
        x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2,
        x1 + r, y2, x1, y2, x1, y2 - r,
        x1, y1 + r, x1, y1, x1 + r, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)


class StreetLifeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("STREETLIFE: ACCRA — Open-World UI Architecture (UE 5.4 UMG)")
        self.geometry("1280x820")
        self.minsize(1040, 700)
        self.configure(bg=C_BG)

        # Core GameState
        self.current_screen = "hud"
        self.is_paused = False
        self.game_hours = 18
        self.game_minutes = 35
        self.last_minute_tick = time.time()

        self.player_money = 350
        self.district = "OSU - OXFORD STREET"
        self.hp = 92.0
        self.armor = 100.0
        self.stamina = 84.0
        self.hydration = 72.0
        self.energy = 64.0

        self.is_driving = False
        self.speed_kmh = 0.0
        self.fuel_pct = 78.0

        self.player_yaw = 0.0
        self.selected_hotbar = 0
        self.near_interactable = True
        self.interact_text = "Press [E] to Talk to Uncle Kwesi"

        self.hotbar_items = [
            ("1", "PHONE", "Tool"),
            ("2", "WATER", "x4"),
            ("3", "PARCEL", "Quest"),
            ("4", "ID CARD", "Doc"),
            ("5", "EMPTY", ""),
            ("6", "EMPTY", ""),
        ]

        self.map_zoom = 1.0
        self.mission_filter = "ALL"
        self.inv_category = "ALL"
        self.settings_tab = "DISPLAY"
        self.notifications = []
        self.rain_drops = [(random.randint(0, 1280), random.randint(0, 760), random.randint(14, 28)) for _ in range(45)]

        self.create_top_strip()
        self.container = tk.Frame(self, bg=C_BG)
        self.container.pack(fill=tk.BOTH, expand=True)

        self.bind("<Escape>", lambda e: self.toggle_pause())
        for idx in range(1, 7):
            self.bind(str(idx), lambda e, s=idx - 1: self.select_hotbar(s))
        self.bind("e", lambda e: self.trigger_interact())
        self.bind("E", lambda e: self.trigger_interact())
        self.bind("v", lambda e: self.toggle_driving())
        self.bind("V", lambda e: self.toggle_driving())

        self.switch_screen("hud")
        self.animate_loop()

    def create_top_strip(self):
        bar = tk.Frame(self, bg="#0B0C0F", height=42)
        bar.pack(side=tk.TOP, fill=tk.X)

        left = tk.Frame(bar, bg="#0B0C0F")
        left.pack(side=tk.LEFT, padx=14, pady=6)
        tk.Label(left, text="STREETLIFE: ACCRA", font=("Segoe UI", 10, "bold"), fg=C_GOLD, bg="#0B0C0F").pack(side=tk.LEFT)
        tk.Label(left, text="  |  UE 5.4 UMG SYSTEM", font=("Segoe UI", 8), fg=C_MUTED, bg="#0B0C0F").pack(side=tk.LEFT)

        nav = tk.Frame(bar, bg="#0B0C0F")
        nav.pack(side=tk.RIGHT, padx=10)
        screens = [
            ("MAIN MENU", "main_menu"),
            ("NEW GAME", "new_game"),
            ("CHARACTER", "char_creation"),
            ("GAME HUD", "hud"),
            ("PAUSE", "pause"),
            ("WORLD MAP", "map"),
            ("MISSIONS", "missions"),
            ("INVENTORY", "inventory"),
            ("DIALOGUE", "dialogue"),
            ("SETTINGS", "settings"),
        ]
        self.nav_btns = {}
        for label, key in screens:
            b = tk.Button(
                nav, text=label, font=("Segoe UI", 7, "bold"),
                bg="#15181F", fg=C_MUTED, activeforeground=C_BG, activebackground=C_GOLD,
                relief=tk.FLAT, padx=7, pady=3, cursor="hand2",
                command=lambda k=key: self.switch_screen(k)
            )
            b.pack(side=tk.LEFT, padx=2, pady=5)
            self.nav_btns[key] = b

    def switch_screen(self, name):
        self.current_screen = name
        self.is_paused = (name == "pause")
        for k, b in self.nav_btns.items():
            if k == name:
                b.configure(bg=C_GOLD, fg=C_BG)
            else:
                b.configure(bg="#15181F", fg=C_MUTED)

        for ch in self.container.winfo_children():
            ch.destroy()

        dispatch = {
            "main_menu": self.render_main_menu,
            "new_game": self.render_new_game,
            "char_creation": self.render_char_creation,
            "hud": self.render_hud,
            "pause": self.render_pause,
            "map": self.render_map,
            "missions": self.render_missions,
            "inventory": self.render_inventory,
            "dialogue": self.render_dialogue,
            "settings": self.render_settings,
        }
        dispatch.get(name, self.render_hud)(self.container)

    def toggle_pause(self):
        if self.current_screen == "hud":
            self.switch_screen("pause")
        elif self.current_screen == "pause":
            self.switch_screen("hud")

    def toggle_driving(self):
        self.is_driving = not self.is_driving
        self.speed_kmh = 54.0 if self.is_driving else 0.0
        self.interact_text = "Press [E] to Exit Vehicle" if self.is_driving else "Press [E] to Enter Vehicle"
        if self.is_driving:
            self.push_notification("VEHICLE", "Entered Accra Compact Sedan", C_GOLD)
        else:
            self.push_notification("ON FOOT", "Exited vehicle", C_MUTED)

    def select_hotbar(self, idx):
        self.selected_hotbar = idx
        item = self.hotbar_items[idx][1]
        if item == "WATER":
            self.stamina = min(100.0, self.stamina + 25.0)
            self.hydration = min(100.0, self.hydration + 20.0)
            self.push_notification("ITEM USED", "Pure Water Sachet: +25% Stamina", C_GREEN)
        elif item == "PHONE":
            self.switch_screen("map")

    def trigger_interact(self):
        if self.current_screen != "hud" or not self.near_interactable:
            return
        if "Talk" in self.interact_text:
            self.switch_screen("dialogue")
        elif "Vehicle" in self.interact_text:
            self.toggle_driving()
        elif "Collect" in self.interact_text:
            self.player_money += 150
            self.push_notification("MONEY RECEIVED", "+GHS 150 Delivery Completed", C_GREEN)
            self.near_interactable = False

    def push_notification(self, title, msg, color=C_GOLD):
        self.notifications.append((title, msg, color, time.time() + 3.5))

    def paint_twilight_accra_scene(self, c, w, h):
        # Stylized dusk sky gradient (warm amber horizon -> muted indigo zenith)
        bands = 18
        for i in range(bands):
            t = i / (bands - 1)
            if t < 0.35:
                col = lerp_hex("#121521", "#33293A", t / 0.35)
            elif t < 0.62:
                col = lerp_hex("#33293A", "#7A4C47", (t - 0.35) / 0.27)
            else:
                col = lerp_hex("#1B1917", "#0D0E10", (t - 0.62) / 0.38)
            y1 = int(h * (i / bands))
            y2 = int(h * ((i + 1) / bands)) + 1
            c.create_rectangle(0, y1, w, y2, fill=col, outline="")

        horizon = h * 0.56
        # Soft sunset glow
        c.create_oval(w * 0.30, horizon - 110, w * 0.44, horizon + 30, fill="#A5694E", outline="")
        c.create_oval(w * 0.33, horizon - 80, w * 0.41, horizon + 10, fill="#D4956A", outline="")

        # Distant rolling ridge & Accra skyline + acacia silhouettes
        ridge = [0, horizon, w * 0.15, horizon - 28, w * 0.35, horizon - 12, w * 0.55, horizon - 22,
                 w * 0.78, horizon - 38, w, horizon - 18, w, h, 0, h]
        c.create_polygon(ridge, fill="#191B18", outline="")

        # Silhouette umbrella trees & urban towers
        for tx, tr in [(w * 0.27, 48), (w * 0.41, 44), (w * 0.61, 40), (w * 0.84, 62)]:
            c.create_line(tx, horizon + 10, tx, horizon - tr * 1.15, fill="#11120F", width=6)
            c.create_oval(tx - tr, horizon - tr * 1.55, tx + tr, horizon - tr * 0.75, fill="#141612", outline="")

        # Dark foreground slope
        c.create_polygon(0, horizon + 40, w * 0.45, horizon + 75, w, horizon + 30, w, h, 0, h, fill="#0D0F0C", outline="")

    # -------------------------------------------------------------
    # SCREEN 4: IN-GAME HUD (OPEN-WORLD LAYOUT + SECTION 5)
    # -------------------------------------------------------------
    def render_hud(self, parent):
        canvas = tk.Canvas(parent, bg=C_BG, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        self.hud_canvas = canvas
        canvas.bind("<Configure>", lambda e: self.redraw_hud())
        self.after(20, self.redraw_hud)

    def redraw_hud(self):
        if not hasattr(self, "hud_canvas") or not self.hud_canvas.winfo_exists():
            return
        c = self.hud_canvas
        w = max(960, c.winfo_width())
        h = max(620, c.winfo_height())
        c.delete("all")

        # 1. Backdrop Scene
        self.paint_twilight_accra_scene(c, w, h)

        # Subtle rain streaks (animated in animate_hud)
        for rx, ry, rlen in self.rain_drops:
            c.create_line(rx, ry, rx - 3, ry + rlen, fill="#6B7280", width=1, tags="rain")

        # 2. TOP-LEFT: FPS + ACTIVE MISSION TRACKER
        c.create_text(22, 20, text="FPS :58", fill=C_TEXT, font=("Consolas", 9, "bold"), anchor="w")

        mx, my = 22, 42
        draw_rounded_rect(c, mx, my, mx + 350, my + 82, r=6, fill=C_PANEL, outline=C_BORDER, width=1)
        c.create_rectangle(mx, my + 6, mx + 4, my + 76, fill=C_GOLD, outline="")
        c.create_text(mx + 14, my + 18, text="MISSION: FIRST DELIVERY", fill=C_GOLD, font=("Segoe UI", 9, "bold"), anchor="w")
        c.create_text(mx + 14, my + 40, text="Deliver package to Oxford Street cyber cafe", fill=C_TEXT, font=("Segoe UI", 9), anchor="w")
        c.create_text(mx + 14, my + 62, text="OBJECTIVE 1/2   •   WAYPOINT: 240m", fill=C_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")

        # 3. TOP-RIGHT: IN-GAME TIME, MONEY (GHS), CURRENT DISTRICT (Section 5)
        rx1, ry1 = w - 268, 20
        draw_rounded_rect(c, rx1, ry1, w - 22, ry1 + 88, r=6, fill=C_PANEL, outline=C_BORDER, width=1)
        c.create_text(w - 36, ry1 + 18, text=f"{self.game_hours:02d}:{self.game_minutes:02d}  |  DUSK",
                      fill=C_MUTED, font=("Consolas", 9, "bold"), anchor="e")
        c.create_text(w - 36, ry1 + 45, text=f"GHS {self.player_money:,}",
                      fill=C_GREEN, font=("Consolas", 16, "bold"), anchor="e")
        c.create_text(w - 36, ry1 + 70, text=self.district,
                      fill=C_GOLD, font=("Segoe UI", 9, "bold"), anchor="e")

        # 4. CENTER RETICLE (+) & CONTEXTUAL INTERACTION PROMPT
        cx, cy = w / 2, h / 2
        c.create_line(cx - 7, cy, cx + 7, cy, fill=C_TEXT, width=2)
        c.create_line(cx, cy - 7, cx, cy + 7, fill=C_TEXT, width=2)

        if self.near_interactable:
            draw_rounded_rect(c, cx - 150, h - 188, cx + 150, h - 154, r=6, fill=C_PANEL, outline=C_GOLD, width=1)
            c.create_rectangle(cx - 140, h - 180, cx - 120, h - 162, fill=C_GOLD, outline="")
            c.create_text(cx - 130, h - 171, text="E", fill=C_BG, font=("Segoe UI", 9, "bold"))
            c.create_text(cx - 110, h - 171, text=self.interact_text, fill=C_TEXT, font=("Segoe UI", 9, "bold"), anchor="w")

        # 5. BOTTOM-LEFT: COMPASS RADAR MINIMAP + HEALTH & ARMOR PILLS
        mm_r = 76
        mm_x, mm_y = 104, h - 166
        c.create_oval(mm_x - mm_r, mm_y - mm_r, mm_x + mm_r, mm_y + mm_r, fill="#111419", outline=C_GOLD, width=2)
        c.create_oval(mm_x - 52, mm_y - 52, mm_x + 52, mm_y + 52, outline="#242B36", dash=(3, 4))
        # Simulated Accra roads inside radar
        c.create_line(mm_x - 62, mm_y + 18, mm_x + 62, mm_y - 18, fill="#262F3D", width=4)
        c.create_line(mm_x - 16, mm_y - 62, mm_x + 20, mm_y + 62, fill="#262F3D", width=3)
        # Mission waypoint marker inside minimap
        c.create_polygon(mm_x + 34, mm_y - 38, mm_x + 41, mm_y - 31, mm_x + 34, mm_y - 24, mm_x + 27, mm_y - 31,
                         fill=C_GOLD, outline=C_BG)
        # Cardinal Markers N/E/S/W
        c.create_text(mm_x, mm_y - mm_r + 11, text="N", fill=C_GOLD, font=("Segoe UI", 8, "bold"))
        c.create_text(mm_x + mm_r - 11, mm_y, text="E", fill=C_TEXT, font=("Segoe UI", 8, "bold"))
        c.create_text(mm_x, mm_y + mm_r - 11, text="S", fill=C_TEXT, font=("Segoe UI", 8, "bold"))
        c.create_text(mm_x - mm_r + 11, mm_y, text="W", fill=C_TEXT, font=("Segoe UI", 8, "bold"))
        # Yellow Player Directional Arrow
        c.create_polygon(mm_x, mm_y - 11, mm_x + 8, mm_y + 9, mm_x, mm_y + 4, mm_x - 8, mm_y + 9,
                         fill=C_GOLD_SOFT, outline=C_BG, width=1)

        # Bottom-Left Vital Pill Bars (matching screenshot structure, mature AAA colours)
        self._draw_pill_bar(c, 26, h - 68, 220, 17, self.hp, C_RED, "♥", f"{int(self.hp)} / 100")
        self._draw_pill_bar(c, 26, h - 42, 220, 17, self.armor, "#4B5563", "◆", f"{int(self.armor)} / 100")

        # 6. BOTTOM-CENTER: LABELED STAMINA BAR + 6-SLOT QUICK HOTBAR (matching screenshot!)
        st_w = 240
        c.create_text(cx, h - 112, text="Stamina", fill=C_TEXT, font=("Segoe UI", 8, "bold"))
        draw_rounded_rect(c, cx - st_w / 2, h - 101, cx + st_w / 2, h - 92, r=4, fill="#161920", outline=C_BORDER, width=1)
        fill_w = max(8, st_w * (self.stamina / 100.0))
        draw_rounded_rect(c, cx - st_w / 2 + 1, h - 100, cx - st_w / 2 + fill_w - 1, h - 93, r=3, fill=C_GOLD, outline="")

        slot_sz = 48
        gap = 8
        total_hb = 6 * slot_sz + 5 * gap
        hx0 = cx - total_hb / 2
        hy0 = h - 82
        for i, (num, title, sub) in enumerate(self.hotbar_items):
            sx1 = hx0 + i * (slot_sz + gap)
            sx2 = sx1 + slot_sz
            is_sel = (i == self.selected_hotbar)
            outline_col = C_GOLD if is_sel else C_BORDER
            draw_rounded_rect(c, sx1, hy0, sx2, hy0 + slot_sz, r=5, fill=C_PANEL, outline=outline_col, width=2 if is_sel else 1, tags=f"hb_{i}")
            if title != "EMPTY":
                c.create_text((sx1 + sx2) / 2, hy0 + 19, text=title[:6], fill=C_TEXT if is_sel else C_MUTED, font=("Segoe UI", 7, "bold"), tags=f"hb_{i}")
                c.create_text((sx1 + sx2) / 2, hy0 + 34, text=sub, fill=C_GREEN if "x" in sub else C_GOLD, font=("Segoe UI", 7), tags=f"hb_{i}")
            c.create_text((sx1 + sx2) / 2, hy0 + slot_sz + 10, text=num, fill=C_GOLD if is_sel else C_MUTED, font=("Segoe UI", 8, "bold"))
            c.tag_bind(f"hb_{i}", "<Button-1>", lambda e, s=i: self.select_hotbar(s))

        # 7. BOTTOM-RIGHT: SURVIVAL STATUS OR VEHICLE TELEMETRY (Section 5)
        if self.is_driving:
            draw_rounded_rect(c, w - 268, h - 116, w - 22, h - 22, r=6, fill=C_PANEL, outline=C_BORDER, width=1)
            c.create_text(w - 165, h - 82, text=f"{int(self.speed_kmh):02d}", fill=C_TEXT, font=("Segoe UI", 28, "bold"), anchor="e")
            c.create_text(w - 155, h - 76, text="KM/H", fill=C_GOLD, font=("Segoe UI", 9, "bold"), anchor="w")
            c.create_text(w - 36, h - 82, text="GEAR 3", fill=C_MUTED, font=("Segoe UI", 8, "bold"), anchor="e")
            self._draw_pill_bar(c, w - 254, h - 50, 200, 16, self.fuel_pct, C_GREEN, "⛽", f"FUEL {int(self.fuel_pct)}%")
        else:
            self._draw_pill_bar(c, w - 246, h - 68, 194, 17, self.hydration, C_BLUE, "💧", f"{int(self.hydration)} / 100", icon_right=True)
            self._draw_pill_bar(c, w - 246, h - 42, 194, 17, self.energy, C_AMBER, "⚡", f"{int(self.energy)} / 100", icon_right=True)

        # Interactive Simulation Test Controls tucked cleanly top-center
        sim_bar = tk.Frame(c, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1)
        sim_bar.place(x=cx - 210, y=14)
        for txt, cmd in [
            ("TOGGLE VEHICLE [V]", self.toggle_driving),
            ("TOGGLE PROMPT [E]", self.toggle_prompt_demo),
            ("+GHS 150", lambda: [setattr(self, "player_money", self.player_money + 150), self.push_notification("MONEY RECEIVED", "+GHS 150 earned", C_GREEN)]),
            ("TEST TOAST", lambda: self.push_notification("NEW LOCATION", "Discovered Makola Market", C_GOLD)),
        ]:
            tk.Button(sim_bar, text=txt, bg=C_CARD, fg=C_TEXT, font=("Segoe UI", 7, "bold"),
                      relief=tk.FLAT, padx=7, pady=3, cursor="hand2", command=cmd).pack(side=tk.LEFT, padx=2, pady=2)

        self.animate_hud()

    def _draw_pill_bar(self, c, x, y, width, height, pct, fill_col, icon, label_txt, icon_right=False):
        bar_x = x if icon_right else x + 26
        icon_x = x + width + 14 if icon_right else x + 10
        draw_rounded_rect(c, bar_x, y, bar_x + width, y + height, r=height // 2, fill="#14171D", outline=C_BORDER, width=1)
        fw = max(height, width * max(0.0, min(1.0, pct / 100.0)))
        draw_rounded_rect(c, bar_x + 1, y + 1, bar_x + fw - 1, y + height - 1, r=(height - 2) // 2, fill=fill_col, outline="")
        c.create_text(bar_x + width / 2, y + height / 2, text=label_txt, fill=C_TEXT, font=("Consolas", 8, "bold"))
        c.create_text(icon_x, y + height / 2, text=icon, fill=fill_col, font=("Segoe UI", 10, "bold"))

    def toggle_prompt_demo(self):
        self.near_interactable = not self.near_interactable
        if self.near_interactable:
            prompts = [
                "Press [E] to Talk to Uncle Kwesi",
                "Press [E] to Collect Parcel",
                "Press [E] to Enter Vehicle",
            ]
            idx = (prompts.index(self.interact_text) + 1) % len(prompts) if self.interact_text in prompts else 0
            self.interact_text = prompts[idx]
        self.redraw_hud()

    def animate_hud(self):
        if not hasattr(self, "hud_canvas") or not self.hud_canvas.winfo_exists():
            return
        c = self.hud_canvas
        w = max(960, c.winfo_width())
        h = max(620, c.winfo_height())

        # Advance in-game clock & rain when NOT paused
        now = time.time()
        if not self.is_paused and (now - self.last_minute_tick) >= 2.0:
            self.last_minute_tick = now
            self.game_minutes += 1
            if self.game_minutes >= 60:
                self.game_minutes = 0
                self.game_hours = (self.game_hours + 1) % 24
            self.redraw_hud()
            return

        c.delete("rain")
        c.delete("notif_tag")
        new_drops = []
        for rx, ry, rlen in self.rain_drops:
            ny = (ry + 12) % h
            nx = (rx - 2) % w
            c.create_line(nx, ny, nx - 3, ny + rlen, fill="#4B5563", width=1, tags="rain")
            new_drops.append((nx, ny, rlen))
        self.rain_drops = new_drops

        # Render Notifications (WBP_Notification)
        self.notifications = [n for n in self.notifications if n[3] > now]
        ny = 120
        for title, msg, col, _ in self.notifications:
            draw_rounded_rect(c, w - 330, ny, w - 22, ny + 46, r=6, fill=C_PANEL, outline=col, width=1.5, tags="notif_tag")
            c.create_rectangle(w - 330, ny + 6, w - 326, ny + 40, fill=col, outline="", tags="notif_tag")
            c.create_text(w - 314, ny + 15, text=title, fill=col, font=("Segoe UI", 8, "bold"), anchor="w", tags="notif_tag")
            c.create_text(w - 314, ny + 32, text=msg, fill=C_TEXT, font=("Segoe UI", 8), anchor="w", tags="notif_tag")
            ny += 54

    # -------------------------------------------------------------
    # SCREEN 1: MAIN MENU (WBP_MainMenu)
    # -------------------------------------------------------------
    def render_main_menu(self, parent):
        canvas = tk.Canvas(parent, bg=C_BG, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 770
        self.paint_twilight_accra_scene(canvas, w, h)

        # Standing Character Silhouette on Right overlooking Accra sunset
        cx, cy = w * 0.72, h * 0.62
        canvas.create_oval(cx - 18, cy - 115, cx + 18, cy - 79, fill="#0D0E12", outline=C_GOLD, width=1)
        canvas.create_polygon(cx - 28, cy - 75, cx + 28, cy - 75, cx + 22, cy + 5, cx - 22, cy + 5, fill="#0D0E12", outline="")
        canvas.create_line(cx - 10, cy + 5, cx - 14, cy + 75, fill="#0D0E12", width=13)
        canvas.create_line(cx + 10, cy + 5, cx + 14, cy + 75, fill="#0D0E12", width=13)

        canvas.create_text(96, 110, text="STREETLIFE", fill=C_TEXT, font=("Segoe UI", 46, "bold"), anchor="w")
        canvas.create_text(96, 170, text="ACCRA", fill=C_GOLD, font=("Segoe UI", 50, "bold"), anchor="w")
        canvas.create_text(100, 218, text="YOUR CITY. YOUR STORY. YOUR RULES.", fill=C_MUTED, font=("Segoe UI", 10, "bold"), anchor="w")
        canvas.create_line(100, 236, 410, 236, fill=C_GOLD, width=2)

        options = [
            ("NEW GAME", lambda: self.switch_screen("new_game")),
            ("CONTINUE", lambda: self.switch_screen("hud")),
            ("LOAD GAME", self.show_load_slots_dialog),
            ("SETTINGS", lambda: self.switch_screen("settings")),
            ("CREDITS", lambda: messagebox.showinfo("Credits", "STREETLIFE: ACCRA\nEngine: Unreal Engine 5.4 (UMG + C++)\nDesigned for Commercial Open-World Release.")),
            ("EXIT GAME", self.confirm_exit_dialog),
        ]

        mf = tk.Frame(canvas, bg=C_BG)
        mf.place(x=96, y=264)
        for text, cmd in options:
            b = tk.Button(mf, text=text, font=("Segoe UI", 11, "bold"), bg=C_PANEL, fg=C_TEXT,
                          activebackground=C_GOLD, activeforeground=C_BG, relief=tk.FLAT,
                          padx=18, pady=9, anchor="w", width=26, cursor="hand2", command=cmd)
            b.pack(pady=3, fill=tk.X)
            b.bind("<Enter>", lambda e, btn=b: btn.configure(bg=C_CARD, fg=C_GOLD))
            b.bind("<Leave>", lambda e, btn=b: btn.configure(bg=C_PANEL, fg=C_TEXT))

    def show_load_slots_dialog(self):
        messagebox.showinfo("Load Save Slot", "Save Slot 01: Osu - Oxford Street | GHS 350 | Mission: First Delivery\n(Uses USaveGame integration via UStreetLifeGameInstance)")

    def confirm_exit_dialog(self):
        if messagebox.askyesno("Confirm Exit", "Are you sure you want to exit STREETLIFE: ACCRA?\nUnsaved progress will be lost."):
            self.destroy()

    # -------------------------------------------------------------
    # SCREEN 2: NEW GAME PROLOGUE (WBP_NewGame)
    # -------------------------------------------------------------
    def render_new_game(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=70, pady=50)
        box = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=36, pady=32)
        box.pack(fill=tk.BOTH, expand=True)

        tk.Label(box, text="NEW GAME — ARRIVAL IN ACCRA", font=("Segoe UI", 18, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w")
        tk.Label(box, text="Choose your starting arrival point before customizing your character.", font=("Segoe UI", 10), fg=C_MUTED, bg=C_PANEL).pack(anchor="w", pady=(4, 20))

        story = (
            "You arrive in Accra with almost nothing and Uncle Kwesi's phone number written on a crumpled receipt. "
            "Take delivery jobs, meet neighborhood contacts, and build your reputation across the city."
        )
        tk.Label(box, text=story, font=("Segoe UI", 11), fg=C_TEXT, bg=C_PANEL, justify=tk.LEFT, wraplength=780).pack(anchor="w", pady=(0, 22))

        origins = tk.Frame(box, bg=C_PANEL)
        origins.pack(fill=tk.X, pady=(0, 24))
        for title, funds in [("MAKOLA TRANSIT HUB  •  STARTING FUNDS: GHS 350", 350), ("JAMESTOWN HARBOR  •  STARTING FUNDS: GHS 250", 250)]:
            card = tk.Frame(origins, bg=C_CARD, highlightbackground=C_GOLD, highlightthickness=1, padx=16, pady=12)
            card.pack(fill=tk.X, pady=5)
            tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg=C_CARD).pack(anchor="w")

        btns = tk.Frame(box, bg=C_PANEL)
        btns.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Button(btns, text="CONTINUE TO CHARACTER CREATION", font=("Segoe UI", 10, "bold"), bg=C_GOLD, fg=C_BG,
                  relief=tk.FLAT, padx=22, pady=10, cursor="hand2", command=lambda: self.switch_screen("char_creation")).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(btns, text="BACK TO MAIN MENU", font=("Segoe UI", 10, "bold"), bg=C_CARD, fg=C_MUTED,
                  relief=tk.FLAT, padx=18, pady=10, cursor="hand2", command=lambda: self.switch_screen("main_menu")).pack(side=tk.LEFT)

    # -------------------------------------------------------------
    # SCREEN 3: CHARACTER CREATION (WBP_CharacterCreation)
    # -------------------------------------------------------------
    def render_char_creation(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=28)

        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=26, pady=22)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(left, text="CHARACTER CREATION", font=("Segoe UI", 15, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w", pady=(0, 6))
        tk.Label(left, text="Architecture ready for modular Skeletal Mesh assets (see Integration Guide).", font=("Segoe UI", 8, "italic"), fg=C_MUTED, bg=C_PANEL).pack(anchor="w", pady=(0, 16))

        tk.Label(left, text="CHARACTER NAME", font=("Segoe UI", 8, "bold"), fg=C_MUTED, bg=C_PANEL).pack(anchor="w")
        ent = tk.Entry(left, font=("Segoe UI", 11), bg=C_CARD, fg=C_TEXT, insertbackground=C_GOLD, relief=tk.FLAT, bd=6)
        ent.insert(0, "Kojo Mensah")
        ent.pack(fill=tk.X, pady=(4, 14))

        for lbl, opts in [
            ("GENDER (ASSET-GATED)", ["Male Preset (Active)", "Female Preset (Pending Skeletal Mesh)"]),
            ("SKIN TONE PRESET", ["Tone 1 (Deep Umber)", "Tone 2 (Warm Bronze)", "Tone 3 (Medium Brown)"]),
            ("HAIRSTYLE", ["Fresh Fade", "Short Afro", "Twists", "Cornrows", "Locs"]),
            ("CLOTHING", ["Vintage Graphic Tee", "Kente Accent Polo", "Street Track Jacket"]),
        ]:
            tk.Label(left, text=lbl, font=("Segoe UI", 8, "bold"), fg=C_MUTED, bg=C_PANEL).pack(anchor="w")
            cb = ttk.Combobox(left, values=opts, state="readonly")
            cb.current(0)
            cb.pack(fill=tk.X, pady=(4, 12))

        btns = tk.Frame(left, bg=C_PANEL)
        btns.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        tk.Button(btns, text="CONFIRM & ENTER ACCRA", font=("Segoe UI", 10, "bold"), bg=C_GOLD, fg=C_BG,
                  relief=tk.FLAT, pady=9, cursor="hand2", command=lambda: self.switch_screen("hud")).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        tk.Button(btns, text="BACK", font=("Segoe UI", 10, "bold"), bg=C_CARD, fg=C_MUTED,
                  relief=tk.FLAT, padx=18, pady=9, cursor="hand2", command=lambda: self.switch_screen("new_game")).pack(side=tk.LEFT)

        right = tk.Frame(pan, bg="#0B0D11", highlightbackground=C_BORDER, highlightthickness=1, width=480)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(20, 0))
        right.pack_propagate(False)
        rc = tk.Canvas(right, bg="#0B0D11", highlightthickness=0)
        rc.pack(fill=tk.BOTH, expand=True)
        rc.create_text(240, 34, text="3D CHARACTER PREVIEW STAGE", fill=C_MUTED, font=("Segoe UI", 9, "bold"))
        rc.create_oval(195, 110, 285, 200, fill="#252A34", outline=C_GOLD, width=2)
        rc.create_polygon(165, 210, 315, 210, 290, 420, 190, 420, fill="#191D24", outline=C_BORDER)
        rc.create_text(240, 500, text="OnCustomizationUpdated() Blueprint Hook Active", fill=C_MUTED, font=("Segoe UI", 8))

    # -------------------------------------------------------------
    # SCREEN 5: PAUSE MENU (WBP_PauseMenu)
    # -------------------------------------------------------------
    def render_pause(self, parent):
        canvas = tk.Canvas(parent, bg=C_BG, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        canvas.create_text(640, 95, text="GAME PAUSED", fill=C_GOLD, font=("Segoe UI", 28, "bold"))
        canvas.create_text(640, 130, text=f"{self.district}  •  {self.game_hours:02d}:{self.game_minutes:02d}  •  GHS {self.player_money:,}  (Simulation Paused)",
                           fill=C_MUTED, font=("Segoe UI", 9, "bold"))
        fr = tk.Frame(canvas, bg=C_BG)
        fr.place(relx=0.5, rely=0.54, anchor="center")
        for lbl, cmd in [
            ("RESUME GAME", lambda: self.switch_screen("hud")),
            ("WORLD MAP", lambda: self.switch_screen("map")),
            ("MISSIONS", lambda: self.switch_screen("missions")),
            ("CHARACTER", lambda: self.switch_screen("char_creation")),
            ("INVENTORY", lambda: self.switch_screen("inventory")),
            ("SETTINGS", lambda: self.switch_screen("settings")),
            ("SAVE GAME", lambda: self.push_notification("SAVED", "Saved to StreetLifeSave_01", C_GREEN)),
            ("RETURN TO MAIN MENU", lambda: self.switch_screen("main_menu")),
        ]:
            tk.Button(fr, text=lbl, font=("Segoe UI", 10, "bold"), bg=C_PANEL, fg=C_TEXT,
                      activebackground=C_GOLD, activeforeground=C_BG, relief=tk.FLAT,
                      pady=8, width=28, cursor="hand2", command=cmd).pack(pady=3)

    # -------------------------------------------------------------
    # SCREEN 6: WORLD MAP (WBP_WorldMap - Zoom, Legend, Unlocked/Locked)
    # -------------------------------------------------------------
    def render_map(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=32, pady=20)

        hdr = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=14, pady=8)
        hdr.pack(fill=tk.X, pady=(0, 10))
        tk.Label(hdr, text="WORLD MAP — GREATER ACCRA (PROTOTYPE LAYOUT)", font=("Segoe UI", 11, "bold"), fg=C_GOLD, bg=C_PANEL).pack(side=tk.LEFT)
        tk.Button(hdr, text="ZOOM +", bg=C_CARD, fg=C_TEXT, font=("Segoe UI", 8, "bold"), relief=tk.FLAT,
                  command=lambda: [setattr(self, "map_zoom", min(1.6, self.map_zoom + 0.15)), self.render_map_canvas()]).pack(side=tk.RIGHT, padx=3)
        tk.Button(hdr, text="ZOOM -", bg=C_CARD, fg=C_TEXT, font=("Segoe UI", 8, "bold"), relief=tk.FLAT,
                  command=lambda: [setattr(self, "map_zoom", max(0.75, self.map_zoom - 0.15)), self.render_map_canvas()]).pack(side=tk.RIGHT, padx=3)

        body = tk.Frame(pan, bg=C_BG)
        body.pack(fill=tk.BOTH, expand=True)

        self.map_canvas = tk.Canvas(body, bg="#0A0D12", highlightbackground=C_BORDER, highlightthickness=1)
        self.map_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        legend = tk.Frame(body, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, width=240, padx=14, pady=14)
        legend.pack(side=tk.RIGHT, fill=tk.Y, padx=(12, 0))
        legend.pack_propagate(False)
        tk.Label(legend, text="MAP LEGEND", font=("Segoe UI", 10, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w", pady=(0, 10))
        for col, name in [
            (C_TEXT, "● Player Location"),
            (C_GOLD, "◆ Main & Side Missions"),
            (C_GREEN, "■ Safe Houses"),
            (C_BLUE, "▲ Shops & Markets"),
            (C_AMBER, "● Vehicle Spawns"),
            ("#4B5563", "✖ Locked Districts"),
        ]:
            tk.Label(legend, text=name, font=("Segoe UI", 9, "bold"), fg=col, bg=C_PANEL).pack(anchor="w", pady=4)

        self.render_map_canvas()

    def render_map_canvas(self):
        c = self.map_canvas
        c.delete("all")
        z = self.map_zoom
        w, h = 900, 620
        c.create_polygon(0, h * 0.78, w, h * 0.68, w, h, 0, h, fill="#09131F", outline="")
        c.create_text(w * 0.5, h * 0.90, text="GULF OF GUINEA", fill="#1E3A5F", font=("Segoe UI", 10, "bold"))

        zones = [
            ("OSU / OXFORD ST (UNLOCKED)", 480, 300, C_GREEN, "SAFEHOUSE & PLAYER"),
            ("MAKOLA MARKET (UNLOCKED)", 300, 230, C_GOLD, "MISSION: FIRST DELIVERY"),
            ("JAMESTOWN (UNLOCKED)", 180, 360, C_BLUE, "SHOPS & HARBOR"),
            ("AIRPORT CITY (LOCKED)", 640, 160, "#4B5563", "REQUIRES REP LVL 3"),
            ("TEMA HARBOUR (LOCKED)", 790, 260, "#4B5563", "LOCKED DISTRICT"),
        ]
        for i in range(len(zones) - 1):
            c.create_line(zones[i][1] * z, zones[i][2] * z, zones[i + 1][1] * z, zones[i + 1][2] * z, fill="#1E2530", width=3)
        for name, x, y, col, sub in zones:
            px, py = x * z, y * z
            c.create_oval(px - 42 * z, py - 42 * z, px + 42 * z, py + 42 * z, outline=col, width=1.5)
            c.create_oval(px - 6, py - 6, px + 6, py + 6, fill=col, outline=C_BG)
            c.create_text(px, py - 18, text=name, fill=C_TEXT if col != "#4B5563" else C_MUTED, font=("Segoe UI", 8, "bold"))
            c.create_text(px, py + 16, text=sub, fill=col, font=("Segoe UI", 7))

    # -------------------------------------------------------------
    # SCREEN 7: MISSIONS (WBP_MissionScreen)
    # -------------------------------------------------------------
    def render_missions(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=24)

        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, width=360, padx=16, pady=16)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 18))
        left.pack_propagate(False)
        tk.Label(left, text="MISSIONS LOG", font=("Segoe UI", 13, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w", pady=(0, 10))
        for title, cat, status in [
            ("FIRST DELIVERY", "MAIN MISSION", "ACTIVE"),
            ("CIRCLE RUNNER", "SIDE MISSION", "AVAILABLE"),
            ("ARRIVAL AT MAKOLA", "MAIN MISSION", "COMPLETED"),
        ]:
            card = tk.Frame(left, bg=C_CARD, padx=10, pady=8, highlightbackground=C_BORDER, highlightthickness=1)
            card.pack(fill=tk.X, pady=4)
            tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg=C_CARD).pack(anchor="w")
            tk.Label(card, text=f"{cat}  •  {status}", font=("Segoe UI", 8, "bold"), fg=C_GOLD if status == "ACTIVE" else C_MUTED, bg=C_CARD).pack(anchor="w")

        right = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=26, pady=24)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        tk.Label(right, text="MISSION: FIRST DELIVERY", font=("Segoe UI", 18, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w")
        tk.Label(right, text="Reward: GHS 150  •  +50 Reputation", font=("Segoe UI", 10, "bold"), fg=C_GREEN, bg=C_PANEL).pack(anchor="w", pady=(4, 16))
        tk.Label(right, text="Collect a package from the local shop in Makola Market and deliver it safely to the designated destination on Oxford Street in Osu.",
                 font=("Segoe UI", 10), fg=C_TEXT, bg=C_PANEL, justify=tk.LEFT, wraplength=540).pack(anchor="w", pady=(0, 16))
        tk.Label(right, text="✓ Collect package from Kwesi's Shop\n• Deliver package to Oxford Street cyber cafe",
                 font=("Segoe UI", 9), fg=C_TEXT, bg=C_PANEL, justify=tk.LEFT).pack(anchor="w")

    # -------------------------------------------------------------
    # SCREEN 8: INVENTORY (WBP_Inventory - 5 Categories)
    # -------------------------------------------------------------
    def render_inventory(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=24)

        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=20, pady=18)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 18))
        tk.Label(left, text="INVENTORY", font=("Segoe UI", 14, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w", pady=(0, 10))

        tabs = tk.Frame(left, bg=C_PANEL)
        tabs.pack(fill=tk.X, pady=(0, 12))
        for cat in ["PERSONAL ITEMS", "CONSUMABLES", "TOOLS", "DOCUMENTS", "MISC"]:
            tk.Label(tabs, text=cat, font=("Segoe UI", 7, "bold"), bg=C_CARD, fg=C_TEXT, padx=8, pady=4).pack(side=tk.LEFT, padx=2)

        grid = tk.Frame(left, bg=C_PANEL)
        grid.pack(fill=tk.BOTH, expand=True)
        items = [
            ("Ghana Card", "Personal Item", "x1"),
            ("Pure Water Sachet", "Consumable (+25% Stamina)", "x4"),
            ("AccraTech Phone", "Tool (GPS & Contacts)", "x1"),
            ("Delivery Parcel", "Important Document", "x1"),
            ("House Key", "Miscellaneous", "x1"),
        ]
        for i, (name, cat, qty) in enumerate(items):
            r, col_i = i // 3, i % 3
            grid.grid_rowconfigure(r, weight=1)
            grid.grid_columnconfigure(col_i, weight=1)
            card = tk.Frame(grid, bg=C_CARD, highlightbackground=C_BORDER, highlightthickness=1, padx=12, pady=12)
            card.grid(row=r, column=col_i, padx=5, pady=5, sticky="nsew")
            tk.Label(card, text=name, font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg=C_CARD).pack(anchor="w")
            tk.Label(card, text=cat, font=("Segoe UI", 8), fg=C_MUTED, bg=C_CARD).pack(anchor="w", pady=4)
            tk.Label(card, text=qty, font=("Segoe UI", 8, "bold"), fg=C_GREEN, bg=C_CARD).pack(anchor="e")

    # -------------------------------------------------------------
    # SCREEN 9: DIALOGUE (WBP_Dialogue)
    # -------------------------------------------------------------
    def render_dialogue(self, parent):
        canvas = tk.Canvas(parent, bg=C_BG, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 770
        self.paint_twilight_accra_scene(canvas, w, h)
        draw_rounded_rect(canvas, 70, h - 250, w - 70, h - 38, r=8, fill=C_PANEL, outline=C_GOLD, width=1.5)
        canvas.create_text(100, h - 220, text="UNCLE KWESI  •  LOCAL SHOPKEEPER", fill=C_GOLD, font=("Segoe UI", 9, "bold"), anchor="w")
        canvas.create_text(100, h - 185, text="\"Collect the package from my counter and drop it at Oxford Street. I'll pay you GHS 150 once it's delivered.\"",
                           fill=C_TEXT, font=("Segoe UI", 11), anchor="w")
        ch = tk.Frame(canvas, bg=C_PANEL)
        ch.place(x=100, y=h - 140)
        for txt, cmd in [
            ("1. Accept Mission (First Delivery — GHS 150)", lambda: [self.push_notification("MISSION STARTED", "First Delivery active", C_GOLD), self.switch_screen("hud")]),
            ("2. Exit Conversation", lambda: self.switch_screen("hud")),
        ]:
            tk.Button(ch, text=txt, font=("Segoe UI", 9, "bold"), bg=C_CARD, fg=C_TEXT, relief=tk.FLAT,
                      padx=14, pady=6, anchor="w", width=48, cursor="hand2", command=cmd).pack(pady=3, fill=tk.X)

    # -------------------------------------------------------------
    # SCREEN 10: SETTINGS (WBP_Settings - 5 Required Categories)
    # -------------------------------------------------------------
    def render_settings(self, parent):
        pan = tk.Frame(parent, bg=C_BG)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=24)
        box = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=26, pady=22)
        box.pack(fill=tk.BOTH, expand=True)
        tk.Label(box, text="SETTINGS (UGameUserSettings INTEGRATED)", font=("Segoe UI", 14, "bold"), fg=C_GOLD, bg=C_PANEL).pack(anchor="w", pady=(0, 12))

        for lbl, val in [
            ("DISPLAY", "Resolution (1280x720 / 1920x1080 / 2560x1440), Window Mode, VSync, Brightness"),
            ("GRAPHICS", "Overall Quality, Textures, Shadows, Anti-Aliasing, View Distance"),
            ("AUDIO", "Master, Music, Sound Effects, Dialogue Volume Sliders"),
            ("CONTROLS", "Keyboard Keybindings, Mouse Sensitivity, Controller Support"),
            ("GAMEPLAY", "Subtitles Toggle, Camera Sensitivity, Camera Y-Inversion"),
        ]:
            row = tk.Frame(box, bg=C_CARD, padx=14, pady=10)
            row.pack(fill=tk.X, pady=4)
            tk.Label(row, text=lbl, font=("Segoe UI", 9, "bold"), fg=C_GOLD, bg=C_CARD, width=16, anchor="w").pack(side=tk.LEFT)
            tk.Label(row, text=val, font=("Segoe UI", 9), fg=C_TEXT, bg=C_CARD, anchor="w").pack(side=tk.LEFT)

        tk.Button(box, text="SAVE PREFERENCES", font=("Segoe UI", 9, "bold"), bg=C_GOLD, fg=C_BG,
                  relief=tk.FLAT, padx=18, pady=8, cursor="hand2",
                  command=lambda: messagebox.showinfo("Settings Saved", "Preferences persisted via UGameUserSettings & USaveGame.")).pack(anchor="w", pady=(14, 0))

    def animate_loop(self):
        if self.current_screen == "hud":
            self.animate_hud()
        self.after(45, self.animate_loop)


if __name__ == "__main__":
    app = StreetLifeApp()
    app.mainloop()
