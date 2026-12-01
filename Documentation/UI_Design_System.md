# STREETLIFE: ACCRA — UI/UX DESIGN SYSTEM & TECHNICAL SPECIFICATION
**Version:** 1.0.0 (AAA Production Standard)  
**Target Engine:** Unreal Engine 5 (UE 5.3 - 5.5+)  
**Subsystem:** Unreal Motion Graphics (UMG) & Slate Core  
**Theme:** Urban West African Open-World Adventure & Life Simulation  
**Tone & Aesthetics:** Premium, Cinematic, Gritty yet aspirational, Minimalist & Tactical  

---

## 1. VISUAL DESIGN LANGUAGE & PHILOSOPHY

`STREETLIFE: ACCRA` tells the story of survival, ambition, hustle, and rise in the beating heart of Accra, Ghana. The visual interface balances:
- The cinematic swagger and precision of *Grand Theft Auto V* and *Watch Dogs*
- The atmospheric grittiness and martial clarity of *Sleeping Dogs*
- An authentic, proud, and vibrant modern Ghanaian identity (warm Ghanaian gold, vibrant market accents, modern African urban typography)

### Principles:
1. **Diegetic Immersion & Subtlety**: The HUD never obscures the action. Information stays tucked along safe margins (title/action safe zones) with high legibility.
2. **Tactile High-End Polish**: Clean 1px precision slate borders, chamfered corner notches, subtle tinted glass backing (`#0B0C0ECC`), and warm gold accent lines.
3. **Typography-First Hierarchy**: High-contrast, bold display fonts for district alerts and mission banners; clean, legible sans-serif for menus and inventory.
4. **Data-Driven Architecture**: Every widget binds to C++ ViewModels, GameInstance, and PlayerController via event delegates rather than polling per-tick.

---

## 2. COLOR PALETTE & DESIGN TOKENS

| Token Name | Hex Code | Linear RGBA (UE5 FLinearColor) | Usage |
| :--- | :--- | :--- | :--- |
| `SL_Color_VoidBlack` | `#08090B` | `(0.003, 0.003, 0.004, 1.0)` | Deepest backdrop, full-screen underlays |
| `SL_Color_StudioGunmetal` | `#2F343A` | `(0.028, 0.034, 0.042, 1.0)` | Upper studio cockpit gradient backdrop |
| `SL_Color_GlassViewport` | `#0D1014` | `(0.005, 0.007, 0.010, 0.94)` | Rounded central obsidian glass viewport |
| `SL_Color_GlassPill` | `#2A3038` | `(0.023, 0.029, 0.039, 0.85)` | Active mode pill (`NORMAL`) & gear selector (`P R N D`) |
| `SL_Color_CharcoalPanel` | `#121418` | `(0.009, 0.011, 0.015, 0.92)`| Standard widget panel & card backing |
| `SL_Color_SurfaceCard` | `#1B1E24` | `(0.018, 0.022, 0.030, 0.85)`| Elevated cards, inventory slots, list items |
| `SL_Color_BorderSlate` | `#2D323E` | `(0.045, 0.052, 0.068, 1.0)` | 1px clean container dividers & frames |
| `SL_Color_GoldAccent` | `#E5A93C` | `(0.776, 0.395, 0.043, 1.0)` | Primary brand accent, selected tabs, waypoints |
| `SL_Color_GoldLuminous` | `#F5C25D` | `(0.910, 0.540, 0.106, 1.0)` | Hover states, active focus, glowing reticles |
| `SL_Color_GoldDeep` | `#B87B1D` | `(0.476, 0.201, 0.011, 1.0)` | Pressed states, secondary gold bevels |
| `SL_Color_TextWhite` | `#F3F4F6` | `(0.890, 0.902, 0.918, 1.0)` | Primary headings, values, key labels |
| `SL_Color_TextMuted` | `#9CA3AF` | `(0.332, 0.365, 0.418, 1.0)` | Subtitles, descriptions, secondary stats |
| `SL_Color_TextDisabled` | `#4B5563` | `(0.068, 0.091, 0.127, 1.0)` | Locked options, unavailable buttons |
| `SL_Color_WarningRed` | `#EF4444` | `(0.843, 0.054, 0.054, 1.0)` | Danger, low health alert, wanted level, cancel |
| `SL_Color_Health` | `#DC2626` | `(0.701, 0.019, 0.019, 1.0)` | Player health bar fill |
| `SL_Color_Stamina` | `#F59E0B` | `(0.910, 0.347, 0.007, 1.0)` | Player stamina bar fill |
| `SL_Color_CediGreen` | `#10B981` | `(0.007, 0.485, 0.208, 1.0)` | Player money (GH₵), mission rewards, success |
| `SL_Color_DistrictCyan` | `#38BDF8` | `(0.040, 0.509, 0.941, 1.0)` | Location badges, point-of-interest markers |

---

## 3. TYPOGRAPHY MATRIX

| Style Role | Font Family / Weight | Tracking | UE5 Size | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **Hero Title** | Display Bold Extended | +2.5px | 44 - 56pt | Game Title, Main District Discovered, Level Up |
| **Section Header** | Display Condensed Bold | +2.0px | 26 - 32pt | Menu headers ("CHARACTER CREATION", "WORLD MAP") |
| **Subheader / Tab** | SemiBold Uppercase | +1.5px | 16 - 20pt | Navigation tabs, active mission titles, card titles |
| **Body Primary** | Clean Sans Regular | +0.5px | 13 - 15pt | Mission objectives, dialogue lines, descriptions |
| **Body Muted / Meta**| Clean Sans Light | 0.0px | 11 - 12pt | Item weight, controls hints, copyright, timestamps |
| **Numeric Monospace**| Monospaced Bold | +1.0px | 16 - 28pt | Currency (`GH₵ 2,450`), Speed (`124 KM/H`), Time (`17:45`) |

---

## 4. SCREEN LAYOUT GRID & RESOLUTION SCALING

- **Reference Resolution:** 1920 × 1080 (16:9).
- **Safe Zone Padding:**
  - Horizontal Safe Margin: `64px` from left and right edges.
  - Vertical Safe Margin: `48px` from top and bottom edges.
- **DPI Scaling Curve:**
  - 1280 × 720  -> Scale 0.667
  - 1920 × 1080 -> Scale 1.000
  - 2560 × 1440 -> Scale 1.333
  - 3840 × 2160 -> Scale 2.000

---

## 5. AUDIO CUE SCHEMA

Every user action triggers defined sound cues configured in `StreetLifeGameInstance`:
- `Cue_Menu_Hover`: Crisp high-frequency tick (10ms, volume 0.25)
- `Cue_Menu_Select`: Deep metallic chime with punch (50ms, volume 0.70)
- `Cue_Menu_Back`: Subdued descending sweep (80ms, volume 0.50)
- `Cue_HUD_Cash`: Rapid Ghanaian cedi counting rustle & register bell (120ms)
- `Cue_HUD_MissionAlert`: Heavy urban bass drop & radio squawk
- `Cue_HUD_LowHealth`: Rhythmic muffled heartbeat with stereo low-pass filter
