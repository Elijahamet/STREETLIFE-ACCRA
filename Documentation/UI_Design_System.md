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
| `SL_Color_VoidBlack` | `#07070A` | `(0.002, 0.002, 0.004, 1.0)` | Deepest backdrop, cinematic letterbox bars |
| `SL_Color_CharcoalBase` | `#0B0B0E` | `(0.004, 0.004, 0.005, 1.0)` | Screen canvas base background |
| `SL_Color_CharcoalPanel` | `#101015` | `(0.006, 0.006, 0.009, 0.92)`| Standard widget panel & detail card backing |
| `SL_Color_SurfaceCard` | `#141418` | `(0.009, 0.009, 0.011, 0.88)`| Option rows, inventory tiles, stat sub-cards |
| `SL_Color_SurfaceActive` | `#1B1B20` | `(0.015, 0.015, 0.019, 0.94)`| Selected option cards & portrait frames |
| `SL_Color_BorderSlate` | `#26262C` | `(0.025, 0.025, 0.032, 1.0)` | 1px crisp hairline container dividers |
| `SL_Color_GoldAccent` | `#D4A24C` | `(0.660, 0.360, 0.072, 1.0)` | Primary warm Accra gold accent, active left border, waypoints |
| `SL_Color_GoldLuminous` | `#E9A64B` | `(0.815, 0.380, 0.070, 1.0)` | Sunset horizon rim, hover highlight |
| `SL_Color_TextWhite` | `#F2EDE3` | `(0.890, 0.855, 0.776, 1.0)` | Warm ivory off-white primary headings & values |
| `SL_Color_TextMuted` | `#B9B4A8` | `(0.485, 0.455, 0.392, 1.0)` | Menu defaults, objective labels |
| `SL_Color_TextSubtle` | `#8F8A7F` | `(0.275, 0.255, 0.212, 1.0)` | Metadata, keybind descriptions, secondary text |
| `SL_Color_WarningRed` | `#C0463A` | `(0.527, 0.061, 0.042, 1.0)` | Restrained terracotta crimson for Health, Low Fuel, Exit/Danger |
| `SL_Color_CediGreen` | `#7DBE8E` | `(0.205, 0.515, 0.270, 1.0)` | Restrained sage-emerald for Money (`GHS 420.00`), rewards, autosave |
| `SL_Color_VehicleBlue` | `#6FA8D8` | `(0.159, 0.392, 0.687, 1.0)` | Map vehicle spawns & secondary telemetry |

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
