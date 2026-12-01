"""
STREETLIFE: ACCRA - AAA Game UI Interactive Simulator & Runtime Player
Styled with Sleek Obsidian Glass, Atmospheric Monochrome Depth & Automotive Telemetry
matching the STREETLIFE: ACCRA UE 5.4 UMG System.
"""

import math
import time
import tkinter as tk
from tkinter import ttk, messagebox

# --- SLEEK MONOCHROME GLASS & ACCRA STUDIO PALETTE ---
C_SHELL_TOP = "#2F343A"      # Upper studio gunmetal backdrop
C_SHELL_MID = "#1B1E24"      # Mid slate backdrop
C_SHELL_BOT = "#0B0D10"      # Deep obsidian bottom
C_VIEW_BG = "#0D1014"        # Framed viewport obsidian glass
C_PANEL = "#12151A"          # Card dark glass surface
C_PANEL_ELEV = "#1A1E25"     # Elevated pill / button surface
C_BORDER = "#2B313B"         # Subtle hairline metallic border
C_BORDER_HI = "#454D5A"      # Highlighted glass edge

C_TEXT = "#F8FAFC"           # Crisp studio off-white
C_TEXT_SOFT = "#CBD5E1"      # Soft silver text
C_TEXT_MUTED = "#7C8594"     # Muted slate grey
C_GOLD = "#E5A93C"           # Restrained Accra Gold accent
C_GREEN = "#10B981"          # Restrained Cedi Emerald
C_RED = "#EF4444"            # Tail-light / Warning Crimson
C_BLUE = "#60A5FA"           # Subtle telemetry ice-blue


def lerp_hex(c1, c2, t):
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def draw_rounded_rect(canvas, x1, y1, x2, y2, r=14, **kwargs):
    pts = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1, x2, y1 + r,
        x2, y2 - r,
        x2, y2, x2 - r, y2,
        x1 + r, y2,
        x1, y2, x1, y2 - r,
        x1, y1 + r,
        x1, y1, x1 + r, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)


class StreetLifeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("STREETLIFE: ACCRA — Tactical Glass & Cockpit UI (UE 5.4 UMG)")
        self.geometry("1280x820")
        self.minsize(1040, 700)
        self.configure(bg=C_SHELL_BOT)

        # Simulation State
        self.current_screen = "hud"
        self.drive_modes = ["NORMAL", "SPORT", "ECO", "ON FOOT"]
        self.drive_mode_idx = 0
        self.gears = ["P", "R", "N", "D"]
        self.gear = "D"
        self.player_hp = 92.0
        self.player_stamina = 88.0
        self.player_money = 14850
        self.player_speed = 67.0
        self.target_speed = 67.0
        self.odometer_km = 13638.4
        self.player_fuel = 82.0
        self.wheel_angle = 0.0
        self.compass_angle = 32.0
        self.nav_dest = "OSU / OXFORD ST"
        self.nav_dist_km = 2.4
        self.radio_station = "ACCRA METRO +"
        self.notifications = []

        self.create_header()
        self.create_body()
        self.switch_screen("hud")

        self.bind("<Up>", lambda e: self.adjust_speed(12))
        self.bind("<Down>", lambda e: self.adjust_speed(-15))
        self.bind("<Escape>", lambda e: self.switch_screen("pause" if self.current_screen == "hud" else "hud"))

        self.animate_loop()

    def create_header(self):
        header = tk.Frame(self, bg="#0B0D10", height=44)
        header.pack(side=tk.TOP, fill=tk.X)

        left_box = tk.Frame(header, bg="#0B0D10")
        left_box.pack(side=tk.LEFT, padx=18, pady=7)

        tk.Label(
            left_box,
            text="STREETLIFE: ACCRA",
            font=("Segoe UI", 11, "bold"),
            fg=C_TEXT,
            bg="#0B0D10"
        ).pack(side=tk.LEFT)

        tk.Label(
            left_box,
            text="  •  YOUR CITY. YOUR STORY. YOUR RULES.",
            font=("Segoe UI", 8),
            fg=C_TEXT_MUTED,
            bg="#0B0D10"
        ).pack(side=tk.LEFT, padx=(4, 0))

        btn_frame = tk.Frame(header, bg="#0B0D10")
        btn_frame.pack(side=tk.RIGHT, padx=16)

        screens = [
            ("COCKPIT HUD", "hud"),
            ("MAIN MENU", "main_menu"),
            ("CHARACTER", "char_creation"),
            ("WORLD MAP", "map"),
            ("MISSIONS", "missions"),
            ("INVENTORY", "inventory"),
            ("PAUSE", "pause"),
            ("DIALOGUE", "dialogue"),
            ("SETTINGS", "settings"),
        ]

        self.nav_buttons = {}
        for text, key in screens:
            b = tk.Button(
                btn_frame,
                text=text,
                font=("Segoe UI", 8, "bold"),
                bg="#14181F",
                fg=C_TEXT_MUTED,
                activebackground=C_TEXT,
                activeforeground=C_SHELL_BOT,
                relief=tk.FLAT,
                bd=0,
                padx=9,
                pady=4,
                cursor="hand2",
                command=lambda k=key: self.switch_screen(k)
            )
            b.pack(side=tk.LEFT, padx=2, pady=6)
            self.nav_buttons[key] = b

    def create_body(self):
        self.container = tk.Frame(self, bg=C_SHELL_BOT)
        self.container.pack(fill=tk.BOTH, expand=True)

    def switch_screen(self, screen_name):
        self.current_screen = screen_name
        for k, btn in self.nav_buttons.items():
            if k == screen_name:
                btn.configure(bg="#272D37", fg=C_TEXT)
            else:
                btn.configure(bg="#14181F", fg=C_TEXT_MUTED)

        for child in self.container.winfo_children():
            child.destroy()

        render_map = {
            "hud": self.render_hud,
            "main_menu": self.render_main_menu,
            "char_creation": self.render_char_creation,
            "map": self.render_map,
            "missions": self.render_missions,
            "inventory": self.render_inventory,
            "pause": self.render_pause,
            "settings": self.render_settings,
            "dialogue": self.render_dialogue,
        }
        render_map.get(screen_name, self.render_hud)(self.container)

    def paint_studio_backdrop(self, canvas, w, h):
        steps = 28
        for i in range(steps):
            t = i / (steps - 1)
            if t < 0.45:
                col = lerp_hex(C_SHELL_TOP, C_SHELL_MID, t / 0.45)
            else:
                col = lerp_hex(C_SHELL_MID, C_SHELL_BOT, (t - 0.45) / 0.55)
            y1 = int(h * (i / steps))
            y2 = int(h * ((i + 1) / steps)) + 1
            canvas.create_rectangle(0, y1, w, y2, fill=col, outline="")

    # -------------------------------------------------------------
    # SCREEN 1: SLEEK MONOCHROME GLASS COCKPIT HUD (REFERENCE STYLE)
    # -------------------------------------------------------------
    def render_hud(self, parent):
        canvas = tk.Canvas(parent, bg=C_SHELL_BOT, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        self.hud_canvas = canvas
        canvas.bind("<Configure>", lambda e: self.redraw_hud_static())
        self.after(20, self.redraw_hud_static)

    def redraw_hud_static(self):
        if not hasattr(self, "hud_canvas") or not self.hud_canvas.winfo_exists():
            return
        c = self.hud_canvas
        w = max(900, c.winfo_width())
        h = max(620, c.winfo_height())
        c.delete("all")

        # 1. Outer vertical studio gradient shell
        self.paint_studio_backdrop(c, w, h)

        # Top-left minimal wallet + time + health strip (quiet monochrome)
        c.create_text(52, 34, text=f"GH₵ {self.player_money:,}   •   21:24", fill=C_TEXT_SOFT, font=("Segoe UI", 9, "bold"), anchor="w")
        # Micro health/stamina hairline bars top-right
        c.create_text(w - 220, 30, text="VIT", fill=C_TEXT_MUTED, font=("Segoe UI", 7, "bold"), anchor="w")
        c.create_rectangle(w - 195, 27, w - 55, 32, fill="#1B2028", outline="")
        c.create_rectangle(w - 195, 27, w - 195 + int(140 * (self.player_hp / 100.0)), 32, fill=C_TEXT_SOFT, outline="")

        c.create_text(w - 220, 42, text="STA", fill=C_TEXT_MUTED, font=("Segoe UI", 7, "bold"), anchor="w")
        c.create_rectangle(w - 195, 39, w - 55, 44, fill="#1B2028", outline="")
        c.create_rectangle(w - 195, 39, w - 195 + int(140 * (self.player_stamina / 100.0)), 44, fill=C_TEXT_MUTED, outline="")

        # 2. TOP CENTER MODE PILL ("NORMAL") - clickable
        pill_w, pill_h = 136, 36
        px1, py1 = w / 2 - pill_w / 2, 22
        px2, py2 = w / 2 + pill_w / 2, 22 + pill_h
        draw_rounded_rect(c, px1, py1, px2, py2, r=8, fill="#2A3038", outline="#48505C", width=1, tags="mode_pill")
        c.create_line(px1 + 10, py1 + 1, px2 - 10, py1 + 1, fill="#6C7584", width=1, tags="mode_pill")
        c.create_text(w / 2, (py1 + py2) / 2, text=self.drive_modes[self.drive_mode_idx],
                      fill=C_TEXT, font=("Segoe UI", 10, "bold"), tags="mode_pill")
        c.tag_bind("mode_pill", "<Button-1>", lambda e: self.cycle_drive_mode())

        # 3. CENTRAL FRAMED OBSIDIAN GLASS VIEWPORT
        vx1, vy1 = 44, 78
        vx2, vy2 = w - 44, h - 98
        vw, vh = vx2 - vx1, vy2 - vy1
        draw_rounded_rect(c, vx1, vy1, vx2, vy2, r=16, fill="#0D1014", outline="#2F3640", width=1)

        # Atmospheric vertical gradient inside viewport
        vsteps = 16
        for i in range(vsteps):
            t = i / (vsteps - 1)
            if t < 0.65:
                col = lerp_hex("#080A0D", "#252A31", t / 0.65)
            else:
                col = lerp_hex("#252A31", "#0D1015", (t - 0.65) / 0.35)
            sy1 = int(vy1 + 12 + (vh - 24) * (i / vsteps))
            sy2 = int(vy1 + 12 + (vh - 24) * ((i + 1) / vsteps)) + 1
            c.create_rectangle(vx1 + 10, sy1, vx2 - 10, sy2, fill=col, outline="")

        # Distant Accra / Aburi Hills & Coastal Skyline Misty Silhouette
        floor_y = vy1 + vh * 0.77
        hill_pts = [
            vx1 + 10, floor_y,
            vx1 + 10, floor_y - vh * 0.25,
            vx1 + vw * 0.08, floor_y - vh * 0.31,
            vx1 + vw * 0.16, floor_y - vh * 0.20,
            vx1 + vw * 0.24, floor_y - vh * 0.14,
            vx1 + vw * 0.48, floor_y - vh * 0.08,
            vx1 + vw * 0.72, floor_y - vh * 0.14,
            vx1 + vw * 0.88, floor_y - vh * 0.22,
            vx1 + vw * 0.96, floor_y - vh * 0.34,
            vx2 - 10, floor_y - vh * 0.22,
            vx2 - 10, floor_y,
        ]
        c.create_polygon(hill_pts, fill="#191D23", outline="")

        # Subtle glossy studio floor gradient line
        c.create_line(vx1 + 20, floor_y, vx2 - 20, floor_y, fill="#383F4B", width=1)

        # Top-Right Navigation Turn Arrow + Destination + Distance (e.g., OSU / OXFORD ST  2.4 km)
        nav_x = vx2 - 175
        nav_y = vy1 + 48
        # Minimalist curved turn arrow
        c.create_line(nav_x - 22, nav_y + 18, nav_x - 22, nav_y + 4, nav_x - 10, nav_y - 2, fill=C_TEXT, width=2.5, smooth=True)
        c.create_polygon(nav_x - 12, nav_y - 7, nav_x - 3, nav_y - 2, nav_x - 11, nav_y + 3, fill=C_TEXT, outline="")

        c.create_text(nav_x + 6, nav_y - 6, text=self.nav_dest, fill=C_TEXT_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        c.create_text(nav_x + 6, nav_y + 12, text=f"{self.nav_dist_km:.1f} km", fill=C_TEXT, font=("Segoe UI", 13), anchor="w")

        # Subtle circular charging/fuel badge below navigation
        badge_x, badge_y = vx2 - 96, nav_y + 62
        c.create_line(badge_x, badge_y + 14, badge_x, badge_y + 42, fill="#2A303A", width=2)
        c.create_oval(badge_x - 14, badge_y - 14, badge_x + 14, badge_y + 14, fill="#222730", outline="#343B46", width=1)
        c.create_text(badge_x, badge_y, text="⚡", fill=C_TEXT_MUTED, font=("Segoe UI", 10))

        # Contextual Interaction Pill (tucked cleanly inside bottom-left of viewport)
        c.create_rectangle(vx1 + 28, vy2 - 42, vx1 + 235, vy2 - 16, fill="#13171E", outline="#313844", width=1)
        c.create_rectangle(vx1 + 34, vy2 - 37, vx1 + 52, vy2 - 21, fill=C_TEXT, outline="")
        c.create_text(vx1 + 43, vy2 - 29, text="E", fill=C_SHELL_BOT, font=("Segoe UI", 8, "bold"))
        c.create_text(vx1 + 60, vy2 - 29, text="INTERACT / ENTER VEHICLE", fill=C_TEXT_SOFT, font=("Segoe UI", 8, "bold"), anchor="w")

        # Bottom Simulation Controls tucked unobtrusively on bottom-right inside viewport
        sim_bar = tk.Frame(c, bg="#11151B", highlightbackground="#2D333D", highlightthickness=1)
        sim_bar.place(x=vx2 - 355, y=vy2 - 44)
        for lbl, cmd, col in [
            ("GAS +", lambda: self.adjust_speed(15), C_TEXT),
            ("BRAKE -", lambda: self.adjust_speed(-20), C_TEXT_SOFT),
            ("+GH₵500", lambda: self.add_cash(500), C_GREEN),
            ("ALERT", lambda: self.trigger_notification("ARRIVING", f"Approaching {self.nav_dest}", C_TEXT), C_GOLD),
        ]:
            tk.Button(sim_bar, text=lbl, bg="#191E26", fg=col, font=("Segoe UI", 7, "bold"),
                      relief=tk.FLAT, padx=7, pady=2, cursor="hand2", command=cmd).pack(side=tk.LEFT, padx=2, pady=2)

        # 4. BOTTOM TELEMETRY BAR (ODO | P R N D | METRO +)
        bar_y = h - 48
        c.create_text(52, bar_y, text=f"ODO   {int(self.odometer_km)} KM", fill=C_TEXT_SOFT, font=("Segoe UI", 10, "bold"), anchor="w")

        # Gear Selector Pills (P R N D)
        gear_spacing = 48
        start_gx = w / 2 - (len(self.gears) - 1) * gear_spacing / 2
        for idx, g in enumerate(self.gears):
            gx = start_gx + idx * gear_spacing
            tag = f"gear_{g}"
            if g == self.gear:
                draw_rounded_rect(c, gx - 20, bar_y - 20, gx + 20, bar_y + 20, r=8, fill="#252B34", outline="#586272", width=1, tags=tag)
                c.create_line(gx - 12, bar_y - 19, gx + 12, bar_y - 19, fill="#7E899B", width=1, tags=tag)
                c.create_text(gx, bar_y, text=g, fill=C_TEXT, font=("Segoe UI", 15, "bold"), tags=tag)
            else:
                c.create_rectangle(gx - 18, bar_y - 18, gx + 18, bar_y + 18, fill="", outline="", tags=tag)
                c.create_text(gx, bar_y, text=g, fill=C_TEXT_MUTED, font=("Segoe UI", 12, "bold"), tags=tag)
            c.tag_bind(tag, "<Button-1>", lambda e, val=g: self.set_gear(val))

        # Bottom Right Station / District Pill
        c.create_text(w - 52, bar_y, text=self.radio_station, fill=C_TEXT_SOFT, font=("Segoe UI", 10, "bold"), anchor="e", tags="radio_btn")
        c.tag_bind("radio_btn", "<Button-1>", lambda e: self.cycle_radio())

        self.animate_hud()

    def cycle_drive_mode(self):
        self.drive_mode_idx = (self.drive_mode_idx + 1) % len(self.drive_modes)
        mode = self.drive_modes[self.drive_mode_idx]
        if mode == "ON FOOT":
            self.target_speed = 6.0
        elif mode == "SPORT":
            self.target_speed = 128.0
        elif mode == "ECO":
            self.target_speed = 52.0
        else:
            self.target_speed = 67.0
        self.trigger_notification("DRIVE MODE", f"Switched profile to {mode}", C_TEXT)
        self.redraw_hud_static()

    def set_gear(self, g):
        self.gear = g
        if g == "P":
            self.target_speed = 0.0
        elif g == "R":
            self.target_speed = 18.0
        elif g == "N":
            self.target_speed = max(0.0, self.target_speed * 0.4)
        elif g == "D":
            self.target_speed = max(67.0, self.target_speed)
        self.redraw_hud_static()

    def cycle_radio(self):
        stations = ["ACCRA METRO +", "OSU NIGHT FM +", "HIGHLIFE 98.5 +", "JAMESTOWN BEATS +"]
        idx = (stations.index(self.radio_station) + 1) % len(stations)
        self.radio_station = stations[idx]
        self.trigger_notification("AUDIO SYSTEM", f"Tuned to {self.radio_station}", C_TEXT_SOFT)
        self.redraw_hud_static()

    def adjust_speed(self, delta):
        self.target_speed = max(0.0, min(220.0, self.target_speed + delta))
        if self.target_speed > 0 and self.gear == "P":
            self.gear = "D"
            self.redraw_hud_static()

    def add_cash(self, amount):
        self.player_money += amount
        self.trigger_notification("CREDIT RECEIVED", f"+GH₵ {amount:,} deposited", C_GREEN)
        self.redraw_hud_static()

    def trigger_notification(self, title, msg, color=C_TEXT):
        self.notifications.append((title, msg, color, time.time() + 3.5))

    def animate_hud(self):
        if not hasattr(self, "hud_canvas") or not self.hud_canvas.winfo_exists():
            return
        c = self.hud_canvas
        w = max(900, c.winfo_width())
        h = max(620, c.winfo_height())

        # Smoothly ease speed toward target
        self.player_speed += (self.target_speed - self.player_speed) * 0.14
        if abs(self.target_speed - self.player_speed) < 0.2:
            self.player_speed = self.target_speed
        self.wheel_angle = (self.wheel_angle + self.player_speed * 0.35) % 360
        self.odometer_km += self.player_speed * 0.00008

        c.delete("dynamic_hud")

        vx1, vy1 = 44, 78
        vx2, vy2 = w - 44, h - 98
        vw, vh = vx2 - vx1, vy2 - vy1
        cx = (vx1 + vx2) / 2
        floor_y = vy1 + vh * 0.77

        # --- 1. TALL CONDENSED SPEED READOUT (TOP LEFT OF VIEWPORT) ---
        spd_int = int(round(self.player_speed))
        # Draw tall ultra-light numeral matching "67 AVS"
        c.create_text(vx1 + 135, vy1 + 92, text=f"{spd_int}", fill=C_TEXT,
                      font=("Segoe UI Light", 64), anchor="w", tags="dynamic_hud")
        unit_lbl = "KM/H" if self.drive_modes[self.drive_mode_idx] != "ON FOOT" else "PACE"
        c.create_text(vx1 + 240, vy1 + 64, text="AVS" if spd_int == 67 else unit_lbl,
                      fill=C_TEXT_SOFT, font=("Segoe UI", 9, "bold"), anchor="w", tags="dynamic_hud")

        # --- 2. SWEEPING PARABOLIC ARC & GLOWING SLIDER NODE ---
        arc_x0 = cx - vw * 0.36
        arc_x2 = cx + vw * 0.36
        arc_y_base = floor_y - 18
        arc_peak_y = vy1 + vh * 0.18

        # Build parabolic curve points using quadratic Bezier P(t) = (1-t)^2 P0 + 2(1-t)t P1 + t^2 P2
        # For vertex at (cx, arc_peak_y), control point y1 = 2*arc_peak_y - arc_y_base
        ctrl_y = 2 * arc_peak_y - arc_y_base
        arc_pts = []
        for step in range(45):
            t = step / 44.0
            bx = (1 - t) ** 2 * arc_x0 + 2 * (1 - t) * t * cx + (t ** 2) * arc_x2
            by = (1 - t) ** 2 * arc_y_base + 2 * (1 - t) * t * ctrl_y + (t ** 2) * arc_y_base
            arc_pts.extend([bx, by])

        c.create_line(arc_pts, fill="#58616E", width=1.6, smooth=True, tags="dynamic_hud")

        # Glowing node along the arc based on speed (0..220 km/h)
        t_node = max(0.05, min(0.95, 0.08 + (self.player_speed / 220.0) * 0.84))
        nx = (1 - t_node) ** 2 * arc_x0 + 2 * (1 - t_node) * t_node * cx + (t_node ** 2) * arc_x2
        ny = (1 - t_node) ** 2 * arc_y_base + 2 * (1 - t_node) * t_node * ctrl_y + (t_node ** 2) * arc_y_base

        # Soft concentric glass glow orb matching reference
        c.create_oval(nx - 14, ny - 14, nx + 14, ny + 14, fill="#2C323B", outline="#6F7987", width=1, tags="dynamic_hud")
        c.create_oval(nx - 7, ny - 7, nx + 7, ny + 7, fill="#505865", outline="", tags="dynamic_hud")
        c.create_oval(nx - 3.5, ny - 3.5, nx + 3.5, ny + 3.5, fill=C_TEXT, outline="", tags="dynamic_hud")

        # --- 3. CENTERPIECE VEHICLE SILHOUETTE & FLOOR REFLECTION ---
        if self.drive_modes[self.drive_mode_idx] == "ON FOOT":
            self._draw_character_centerpiece(c, cx, floor_y)
        else:
            self._draw_suv_centerpiece(c, cx, floor_y)

        # --- 4. NOTIFICATIONS (SLEEK MONOCHROME GLASS TOASTS) ---
        now = time.time()
        self.notifications = [n for n in self.notifications if n[3] > now]
        ny_toast = vy1 + 14
        for title, msg, col, _ in self.notifications:
            draw_rounded_rect(c, cx - 170, ny_toast, cx + 170, ny_toast + 42, r=8,
                              fill="#14181F", outline="#48505C", width=1, tags="dynamic_hud")
            c.create_text(cx, ny_toast + 14, text=title, fill=col, font=("Segoe UI", 8, "bold"), tags="dynamic_hud")
            c.create_text(cx, ny_toast + 29, text=msg, fill=C_TEXT_MUTED, font=("Segoe UI", 8), tags="dynamic_hud")
            ny_toast += 50

    def _draw_suv_centerpiece(self, c, cx, floor_y):
        # Floor shadow & subtle specular reflection
        c.create_oval(cx - 265, floor_y - 14, cx + 265, floor_y + 18, fill="#080A0D", outline="", tags="dynamic_hud")
        # Taillight red floor reflection (matching reference image!)
        c.create_oval(cx + 150, floor_y - 2, cx + 225, floor_y + 34, fill="#2A0E12", outline="", tags="dynamic_hud")

        # Sleek Fastback SUV Body Polygon (left-facing)
        y_sill = floor_y - 36
        body_pts = [
            cx - 245, y_sill - 2,     # front splitter bottom
            cx - 252, y_sill - 34,    # front bumper nose
            cx - 242, y_sill - 58,    # hood front edge
            cx - 125, y_sill - 78,    # base of windshield
            cx - 30, y_sill - 126,    # roof peak
            cx + 110, y_sill - 122,   # sloping coupe roofline
            cx + 215, y_sill - 86,    # rear spoiler edge
            cx + 238, y_sill - 55,    # rear tailgate
            cx + 236, y_sill - 14,    # rear diffuser
            cx + 200, y_sill - 4,
            cx - 210, y_sill - 4,
        ]
        c.create_polygon(body_pts, fill="#353A42", outline="#687280", width=1.4, smooth=True, tags="dynamic_hud")

        # Upper body metallic highlight sheen
        sheen_pts = [
            cx - 235, y_sill - 54,
            cx - 120, y_sill - 74,
            cx - 28, y_sill - 121,
            cx + 108, y_sill - 117,
            cx + 206, y_sill - 84,
            cx + 180, y_sill - 68,
            cx - 140, y_sill - 62,
        ]
        c.create_polygon(sheen_pts, fill="#4B525D", outline="", smooth=True, tags="dynamic_hud")

        # Tinted Fastback Side Glass Greenhouse
        glass_pts = [
            cx - 102, y_sill - 78,
            cx - 20, y_sill - 115,
            cx + 95, y_sill - 112,
            cx + 178, y_sill - 82,
            cx + 140, y_sill - 74,
            cx - 90, y_sill - 73,
        ]
        c.create_polygon(glass_pts, fill="#0B0D11", outline="#9AA4B2", width=1.2, smooth=True, tags="dynamic_hud")
        # B-pillar & C-pillar dividers
        c.create_line(cx + 14, y_sill - 114, cx + 12, y_sill - 73, fill="#1E232B", width=6, tags="dynamic_hud")
        c.create_line(cx + 98, y_sill - 112, cx + 92, y_sill - 73, fill="#1E232B", width=5, tags="dynamic_hud")

        # Headlight crisp LED streak (left front)
        c.create_line(cx - 246, y_sill - 46, cx - 205, y_sill - 50, fill="#F8FAFC", width=3, tags="dynamic_hud")
        # Taillight glowing crimson streak (right rear, matching reference!)
        c.create_line(cx + 195, y_sill - 76, cx + 248, y_sill - 74, fill="#EF4444", width=4, tags="dynamic_hud")
        c.create_line(cx + 215, y_sill - 75, cx + 275, y_sill - 73, fill="#7F1D1D", width=2, tags="dynamic_hud")

        # Lower Rocker Panel Trim
        c.create_line(cx - 112, y_sill - 10, cx + 112, y_sill - 10, fill="#1D2229", width=8, tags="dynamic_hud")

        # Front & Rear Wheel Arches + Multi-spoke Silver Alloy Wheels
        for wx in (cx - 156, cx + 152):
            wy = floor_y - 38
            r_tire = 41
            r_rim = 29
            # Arch cutout
            c.create_oval(wx - r_tire - 6, wy - r_tire - 6, wx + r_tire + 6, wy + r_tire + 6,
                          fill="#0A0C0F", outline="#5A6370", width=2, tags="dynamic_hud")
            # Tire rubber
            c.create_oval(wx - r_tire, wy - r_tire, wx + r_tire, wy + r_tire,
                          fill="#101216", outline="#2E343D", width=1.5, tags="dynamic_hud")
            # Bright metallic alloy rim
            c.create_oval(wx - r_rim, wy - r_rim, wx + r_rim, wy + r_rim,
                          fill="#20252C", outline="#D1D5DB", width=2, tags="dynamic_hud")
            # Rotating spokes
            for k in range(10):
                ang = math.radians(self.wheel_angle + k * 36)
                sx = wx + (r_rim - 2) * math.cos(ang)
                sy = wy + (r_rim - 2) * math.sin(ang)
                c.create_line(wx, wy, sx, sy, fill="#CBD5E1", width=1.8, tags="dynamic_hud")
            # Center hub cap
            c.create_oval(wx - 7, wy - 7, wx + 7, wy + 7, fill="#111419", outline="#E2E8F0", width=1.5, tags="dynamic_hud")

    def _draw_character_centerpiece(self, c, cx, floor_y):
        c.create_oval(cx - 75, floor_y - 10, cx + 75, floor_y + 12, fill="#080A0D", outline="", tags="dynamic_hud")
        c.create_oval(cx - 26, floor_y - 185, cx + 26, floor_y - 133, fill="#2E343E", outline="#94A3B8", width=1.5, tags="dynamic_hud")
        c.create_polygon(cx - 42, floor_y - 125, cx + 42, floor_y - 125, cx + 30, floor_y - 50, cx - 30, floor_y - 50,
                         fill="#222730", outline="#64748B", width=1.2, tags="dynamic_hud")
        c.create_line(cx - 16, floor_y - 50, cx - 22, floor_y, fill="#181C23", width=18, tags="dynamic_hud")
        c.create_line(cx + 16, floor_y - 50, cx + 22, floor_y, fill="#181C23", width=18, tags="dynamic_hud")
        c.create_text(cx, floor_y - 159, text="KOFI", fill=C_TEXT, font=("Segoe UI", 9, "bold"), tags="dynamic_hud")

    # -------------------------------------------------------------
    # SCREEN 2: MAIN MENU (MATCHING MONOCHROME STUDIO GLASS STYLE)
    # -------------------------------------------------------------
    def render_main_menu(self, parent):
        canvas = tk.Canvas(parent, bg=C_SHELL_BOT, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 770
        self.paint_studio_backdrop(canvas, w, h)

        # Framed background glass card
        draw_rounded_rect(canvas, 44, 44, w - 44, h - 44, r=16, fill="#0D1014", outline="#2E3540", width=1)
        self._draw_suv_centerpiece(canvas, w * 0.68, h * 0.66)

        canvas.create_text(105, 130, text="STREETLIFE", fill=C_TEXT, font=("Segoe UI Light", 46), anchor="w")
        canvas.create_text(105, 195, text="ACCRA", fill=C_TEXT, font=("Segoe UI", 52, "bold"), anchor="w")
        canvas.create_text(108, 244, text="YOUR CITY. YOUR STORY. YOUR RULES.", fill=C_TEXT_MUTED, font=("Segoe UI", 10, "bold"), anchor="w")
        canvas.create_line(108, 264, 380, 264, fill="#47505E", width=1)

        options = [
            ("NEW GAME", lambda: self.switch_screen("char_creation")),
            ("CONTINUE  •  OSU DISTRICT", lambda: self.switch_screen("hud")),
            ("WORLD MAP", lambda: self.switch_screen("map")),
            ("MISSIONS LOG", lambda: self.switch_screen("missions")),
            ("SETTINGS", lambda: self.switch_screen("settings")),
            ("EXIT TO DESKTOP", self.destroy),
        ]

        menu_frame = tk.Frame(canvas, bg="#0D1014")
        menu_frame.place(x=105, y=290)

        for text, cmd in options:
            btn = tk.Button(
                menu_frame,
                text=text,
                font=("Segoe UI", 10, "bold"),
                bg="#151920",
                fg=C_TEXT_SOFT,
                activebackground="#2B323D",
                activeforeground=C_TEXT,
                relief=tk.FLAT,
                bd=0,
                padx=18,
                pady=10,
                anchor="w",
                width=28,
                cursor="hand2",
                command=cmd
            )
            btn.pack(pady=4, fill=tk.X)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#272E38", fg=C_TEXT))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg="#151920", fg=C_TEXT_SOFT))

    # -------------------------------------------------------------
    # SCREEN 3: CHARACTER CREATION
    # -------------------------------------------------------------
    def render_char_creation(self, parent):
        pan = tk.Frame(parent, bg=C_SHELL_BOT)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=28)

        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=28, pady=24)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(left, text="IDENTITY CONFIGURATION", font=("Segoe UI", 15, "bold"), fg=C_TEXT, bg=C_PANEL).pack(anchor="w", pady=(0, 16))

        tk.Label(left, text="FULL NAME", font=("Segoe UI", 8, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        name_ent = tk.Entry(left, font=("Segoe UI", 11), bg=C_PANEL_ELEV, fg=C_TEXT, insertbackground=C_TEXT, relief=tk.FLAT, bd=6)
        name_ent.insert(0, "Kofi Mensah")
        name_ent.pack(fill=tk.X, pady=(4, 16))

        tk.Label(left, text="GENDER", font=("Segoe UI", 8, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        g_frame = tk.Frame(left, bg=C_PANEL)
        g_frame.pack(fill=tk.X, pady=(4, 16))
        tk.Button(g_frame, text="MALE", bg="#2B323D", fg=C_TEXT, font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=22, pady=6).pack(side=tk.LEFT, padx=(0, 8))
        tk.Button(g_frame, text="FEMALE", bg=C_PANEL_ELEV, fg=C_TEXT_MUTED, font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=22, pady=6).pack(side=tk.LEFT)

        tk.Label(left, text="SKIN TONE PRESET", font=("Segoe UI", 8, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        st_frame = tk.Frame(left, bg=C_PANEL)
        st_frame.pack(fill=tk.X, pady=(4, 16))
        for tone in ["#26190F", "#3B2219", "#563321", "#7A4930", "#A06443"]:
            tk.Button(st_frame, bg=tone, width=4, height=2, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=3)

        tk.Label(left, text="HAIRSTYLE", font=("Segoe UI", 8, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        hair_cb = ttk.Combobox(left, values=["Low Fade Cut", "Dreadlock Locs", "Textured Afro", "Cornrow Braids"], state="readonly")
        hair_cb.current(0)
        hair_cb.pack(fill=tk.X, pady=(4, 16))

        tk.Label(left, text="ATTIRE PRESET", font=("Segoe UI", 8, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w")
        outfit_cb = ttk.Combobox(left, values=["Osu Monochrome Jacket", "Accra Streetwear Tee", "Linen City Shirt"], state="readonly")
        outfit_cb.current(0)
        outfit_cb.pack(fill=tk.X, pady=(4, 22))

        btn_box = tk.Frame(left, bg=C_PANEL)
        btn_box.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Button(btn_box, text="CONFIRM & ENTER ACCRA", font=("Segoe UI", 10, "bold"), bg="#2D3440", fg=C_TEXT,
                  relief=tk.FLAT, pady=10, cursor="hand2", command=lambda: self.switch_screen("hud")).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        tk.Button(btn_box, text="BACK", font=("Segoe UI", 10, "bold"), bg=C_PANEL_ELEV, fg=C_TEXT_MUTED,
                  relief=tk.FLAT, pady=10, cursor="hand2", command=lambda: self.switch_screen("main_menu")).pack(side=tk.LEFT)

        right = tk.Frame(pan, bg="#0D1014", highlightbackground=C_BORDER, highlightthickness=1)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(20, 0))
        rc = tk.Canvas(right, bg="#0D1014", highlightthickness=0)
        rc.pack(fill=tk.BOTH, expand=True)
        self.paint_studio_backdrop(rc, 620, 680)
        rc.create_text(300, 36, text="CHARACTER VIEWPORT", fill=C_TEXT_MUTED, font=("Segoe UI", 9, "bold"))
        self._draw_character_centerpiece(rc, 300, 560)

    # -------------------------------------------------------------
    # SCREEN 4: WORLD MAP
    # -------------------------------------------------------------
    def render_map(self, parent):
        pan = tk.Frame(parent, bg=C_SHELL_BOT)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=24)

        hdr = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=16, pady=10)
        hdr.pack(fill=tk.X, pady=(0, 12))
        tk.Label(hdr, text="ACCRA NAVIGATION SYSTEM", font=("Segoe UI", 12, "bold"), fg=C_TEXT, bg=C_PANEL).pack(side=tk.LEFT)
        tk.Label(hdr, text=f"ACTIVE ROUTE: {self.nav_dest} ({self.nav_dist_km:.1f} KM)", font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(side=tk.RIGHT)

        canvas = tk.Canvas(pan, bg="#0C0F13", highlightbackground=C_BORDER, highlightthickness=1)
        canvas.pack(fill=tk.BOTH, expand=True)

        w, h = 1180, 620
        canvas.create_polygon(0, h * 0.78, w * 0.3, h * 0.72, w * 0.6, h * 0.82, w, h * 0.68, w, h, 0, h, fill="#091018", outline="")
        canvas.create_line(0, h * 0.78, w * 0.3, h * 0.72, w * 0.6, h * 0.82, w, h * 0.68, fill="#223042", width=2)

        districts = [
            ("JAMESTOWN", 220, 360),
            ("MAKOLA", 410, 240),
            ("OSU / OXFORD ST", 620, 330),
            ("CANTONMENTS", 650, 220),
            ("AIRPORT CITY", 760, 150),
            ("LABADI BEACH", 950, 410),
        ]
        for i in range(len(districts) - 1):
            canvas.create_line(districts[i][1], districts[i][2], districts[i + 1][1], districts[i + 1][2], fill="#1F2631", width=3)

        for name, dx, dy in districts:
            canvas.create_oval(dx - 55, dy - 55, dx + 55, dy + 55, outline="#212832", width=1)
            canvas.create_oval(dx - 5, dy - 5, dx + 5, dy + 5, fill=C_TEXT_SOFT, outline="")
            canvas.create_text(dx, dy - 16, text=name, fill=C_TEXT, font=("Segoe UI", 8, "bold"))

    # -------------------------------------------------------------
    # SCREEN 5: MISSIONS
    # -------------------------------------------------------------
    def render_missions(self, parent):
        pan = tk.Frame(parent, bg=C_SHELL_BOT)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=24)

        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, width=360, padx=16, pady=16)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 18))
        left.pack_propagate(False)

        tk.Label(left, text="CONTRACTS & OBJECTIVES", font=("Segoe UI", 12, "bold"), fg=C_TEXT, bg=C_PANEL).pack(anchor="w", pady=(0, 12))
        for title, status, col in [
            ("FIRST DELIVERY", "ACTIVE", C_TEXT),
            ("AIRPORT TRANSIT", "AVAILABLE", C_TEXT_MUTED),
            ("JAMESTOWN CIRCUIT", "AVAILABLE", C_TEXT_MUTED),
        ]:
            card = tk.Frame(left, bg=C_PANEL_ELEV, padx=12, pady=10, highlightbackground=C_BORDER, highlightthickness=1)
            card.pack(fill=tk.X, pady=4)
            tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg=C_PANEL_ELEV).pack(anchor="w")
            tk.Label(card, text=status, font=("Segoe UI", 8, "bold"), fg=col, bg=C_PANEL_ELEV).pack(anchor="w")

        right = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=26, pady=24)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        tk.Label(right, text="FIRST DELIVERY", font=("Segoe UI Light", 26), fg=C_TEXT, bg=C_PANEL).pack(anchor="w")
        tk.Label(right, text="JAMESTOWN  •  UNCLE KWAME  •  REWARD GH₵ 2,500", font=("Segoe UI", 9, "bold"), fg=C_TEXT_MUTED, bg=C_PANEL).pack(anchor="w", pady=(2, 18))
        tk.Label(right, text="Collect the sealed package at Jamestown Market and deliver it cleanly through Osu without damaging the vehicle.",
                 font=("Segoe UI", 10), fg=C_TEXT_SOFT, bg=C_PANEL, justify=tk.LEFT, wraplength=540).pack(anchor="w")

    # -------------------------------------------------------------
    # SCREEN 6: INVENTORY
    # -------------------------------------------------------------
    def render_inventory(self, parent):
        pan = tk.Frame(parent, bg=C_SHELL_BOT)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=24)

        left = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=22, pady=18)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 18))
        tk.Label(left, text="EQUIPMENT & CARGO", font=("Segoe UI", 13, "bold"), fg=C_TEXT, bg=C_PANEL).pack(anchor="w", pady=(0, 14))

        grid = tk.Frame(left, bg=C_PANEL)
        grid.pack(fill=tk.BOTH, expand=True)
        items = [
            ("GHANA CARD", "Citizen Identification", 1),
            ("SMARTPHONE", "Encrypted Comms", 1),
            ("PLANTAIN CHIPS", "+25 Health", 4),
            ("ENERGY DRINK", "Stamina Boost", 2),
            ("LOCKPICK SET", "Access Tool", 3),
            ("SUV KEY FOB", "Primary Vehicle", 1),
        ]
        for i, (name, desc, qty) in enumerate(items):
            r, col_i = i // 3, i % 3
            grid.grid_rowconfigure(r, weight=1)
            grid.grid_columnconfigure(col_i, weight=1)
            card = tk.Frame(grid, bg=C_PANEL_ELEV, highlightbackground=C_BORDER, highlightthickness=1, padx=14, pady=14)
            card.grid(row=r, column=col_i, padx=6, pady=6, sticky="nsew")
            tk.Label(card, text=name, font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg=C_PANEL_ELEV).pack(anchor="w")
            tk.Label(card, text=desc, font=("Segoe UI", 8), fg=C_TEXT_MUTED, bg=C_PANEL_ELEV).pack(anchor="w", pady=4)
            tk.Label(card, text=f"x{qty}", font=("Segoe UI", 9, "bold"), fg=C_TEXT_SOFT, bg=C_PANEL_ELEV).pack(anchor="e")

    # -------------------------------------------------------------
    # SCREEN 7: PAUSE
    # -------------------------------------------------------------
    def render_pause(self, parent):
        canvas = tk.Canvas(parent, bg=C_SHELL_BOT, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        self.paint_studio_backdrop(canvas, 1280, 770)
        canvas.create_text(640, 120, text="SYSTEM PAUSED", fill=C_TEXT, font=("Segoe UI Light", 34))
        frame = tk.Frame(canvas, bg=C_SHELL_MID)
        frame.place(relx=0.5, rely=0.55, anchor="center")
        for text, cmd in [
            ("RESUME", lambda: self.switch_screen("hud")),
            ("WORLD MAP", lambda: self.switch_screen("map")),
            ("MISSIONS", lambda: self.switch_screen("missions")),
            ("INVENTORY", lambda: self.switch_screen("inventory")),
            ("SETTINGS", lambda: self.switch_screen("settings")),
            ("MAIN MENU", lambda: self.switch_screen("main_menu")),
        ]:
            tk.Button(frame, text=text, font=("Segoe UI", 10, "bold"), bg=C_PANEL_ELEV, fg=C_TEXT_SOFT,
                      relief=tk.FLAT, pady=9, width=26, cursor="hand2", command=cmd).pack(pady=4)

    # -------------------------------------------------------------
    # SCREEN 8: SETTINGS
    # -------------------------------------------------------------
    def render_settings(self, parent):
        pan = tk.Frame(parent, bg=C_SHELL_BOT)
        pan.pack(fill=tk.BOTH, expand=True, padx=44, pady=24)
        box = tk.Frame(pan, bg=C_PANEL, highlightbackground=C_BORDER, highlightthickness=1, padx=28, pady=24)
        box.pack(fill=tk.BOTH, expand=True)
        tk.Label(box, text="SYSTEM SETTINGS", font=("Segoe UI", 14, "bold"), fg=C_TEXT, bg=C_PANEL).pack(anchor="w", pady=(0, 18))
        for lbl, opts in [
            ("RESOLUTION", ["1920 x 1080", "2560 x 1440", "3840 x 2160"]),
            ("DISPLAY MODE", ["Fullscreen", "Borderless", "Windowed"]),
            ("GRAPHICS PRESET", ["Epic", "High", "Medium"]),
        ]:
            rf = tk.Frame(box, bg=C_PANEL)
            rf.pack(fill=tk.X, pady=8)
            tk.Label(rf, text=lbl, font=("Segoe UI", 9, "bold"), fg=C_TEXT_SOFT, bg=C_PANEL, width=26, anchor="w").pack(side=tk.LEFT)
            cb = ttk.Combobox(rf, values=opts, state="readonly", width=32)
            cb.current(0)
            cb.pack(side=tk.LEFT)

    # -------------------------------------------------------------
    # SCREEN 9: DIALOGUE
    # -------------------------------------------------------------
    def render_dialogue(self, parent):
        canvas = tk.Canvas(parent, bg=C_SHELL_BOT, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        w, h = 1280, 770
        self.paint_studio_backdrop(canvas, w, h)
        draw_rounded_rect(canvas, 64, h - 250, w - 64, h - 44, r=14, fill="#0E1116", outline=C_BORDER_HI, width=1)
        canvas.create_text(96, h - 220, text="UNCLE KWAME  •  JAMESTOWN", fill=C_TEXT_MUTED, font=("Segoe UI", 9, "bold"), anchor="w")
        canvas.create_text(96, h - 185, text="\"Deliver the parcel to Osu Oxford Street cleanly. Stay sharp on the highway.\"",
                           fill=C_TEXT, font=("Segoe UI", 12), anchor="w")
        ch = tk.Frame(canvas, bg="#0E1116")
        ch.place(x=96, y=h - 135)
        for text, cmd in [
            ("1. Accept contract and depart", lambda: self.switch_screen("hud")),
            ("2. Check city route first", lambda: self.switch_screen("map")),
        ]:
            tk.Button(ch, text=text, font=("Segoe UI", 9, "bold"), bg=C_PANEL_ELEV, fg=C_TEXT_SOFT,
                      relief=tk.FLAT, padx=14, pady=6, anchor="w", width=46, cursor="hand2", command=cmd).pack(pady=3, fill=tk.X)

    def animate_loop(self):
        if self.current_screen == "hud":
            self.animate_hud()
        self.after(33, self.animate_loop)


if __name__ == "__main__":
    app = StreetLifeApp()
    app.mainloop()
