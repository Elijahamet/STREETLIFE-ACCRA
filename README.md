
# STREETLIFE: ACCRA



> **YOUR CITY. YOUR STORY. YOUR RULES.**


**STREETLIFE: ACCRA** is a AAA 3D open-world, third-person adventure and city-life simulation set in a vibrant fictional Ghanaian metropolis inspired by Accra. The player arrives with very little money and must work, complete missions, meet contacts across diverse neighbourhoods, and gradually build their reputation and empire.

---

## 🎮 PROJECT & UI OVERVIEW

This repository houses the complete Unreal Engine 5 (UE 5.4+) architecture and UMG user interface system designed to meet the presentation standards of *Grand Theft Auto V*, *Sleeping Dogs*, and *Watch Dogs*, enriched with a distinct, authentic Ghanaian visual identity.

### Visual Design System
- **Palette:** Deep Charcoal (`#08090B`), Warm Accra Gold (`#E5A93C`), Cedi Emerald Green (`#10B981`), Warning Crimson (`#EF4444`), Off-White (`#F3F4F6`), Muted Slate (`#9CA3AF`).
- **Framework:** Unreal Motion Graphics (UMG) + C++ Base Classes + Slate Core.
- **DPI Scaling:** ShortestSide scaling curve supporting 720p, 1080p, 1440p, and 4K resolutions.

---

## 📁 REPOSITORY STRUCTURE

```
STREETLIFE-ACCRA/
├── StreetLifeAccra.uproject         # Unreal Engine 5 Project Descriptor
├── Config/                          # Engine, Game, Input, and Scalability Configs
│   ├── DefaultEngine.ini            # Maps, DPI Curve, Lumen/Nanite settings
│   ├── DefaultGame.ini              # Project metadata & packaging rules
│   ├── DefaultInput.ini             # Keyboard, Mouse & Gamepad action mappings
│   ├── DefaultScalability.ini       # Low/Med/High/Epic graphics quality presets
│   └── DefaultEditor.ini
├── Source/StreetLifeAccra/          # Native C++ Architecture
│   ├── Public/
│   │   ├── StreetLifeAccra.h
│   │   ├── StreetLifeUITypes.h      # Missions, Inventory, Dialogue, Map structs
│   │   ├── StreetLifeSaveGame.h     # USaveGame profile serialization
│   │   ├── StreetLifeGameInstance.h # Global money, missions, audio manager
│   │   ├── StreetLifeGameMode.h     # GameMode initialization
│   │   ├── StreetLifePlayerController.h # Input mode & HUD coordinator
│   │   └── UI/                      # UUserWidget C++ Base Classes
│   │       ├── StreetLifeMainMenuWidget.h
│   │       ├── StreetLifeCharacterCreationWidget.h
│   │       ├── StreetLifeHUDWidget.h
│   │       ├── StreetLifePauseMenuWidget.h
│   │       ├── StreetLifeWorldMapWidget.h
│   │       ├── StreetLifeMissionWidget.h
│   │       ├── StreetLifeInventoryWidget.h
│   │       ├── StreetLifeSettingsWidget.h
│   │       ├── StreetLifeDialogueWidget.h
│   │       ├── StreetLifeNotificationWidget.h
│   │       └── StreetLifeConfirmationDialog.h
│   └── Private/                     # C++ Implementations
├── Content/UI/                      # UI Blueprints, Vector Art, and Icons
│   ├── Art/                         # High-res SVG vector maps, HUD gauges, logo
│   │   ├── StreetLife_Logo.svg
│   │   ├── Accra_City_VectorMap.svg
│   │   ├── HUD_Minimap_Radar_Compass.svg
│   │   └── HUD_Health_Stamina_Speedometer.svg
│   ├── Icons/                       # Currency, keys, inventory item icons
│   │   ├── Icon_Currency_GHS.svg
│   │   ├── HUD_Interaction_KeyBadges.svg
│   │   └── Icons_Inventory_Pack.svg
│   └── Widgets/                     # Widget Blueprint Manifests
│       └── WidgetBlueprintManifest.json
├── Documentation/                   # Comprehensive Guides & Specs
│   ├── UI_Design_System.md          # Color tokens, typography, safe margins
│   └── UI_Architecture_Integration_Guide.md # Subsystems & Integration Matrix
└── Tools/
    └── ValidateUIArchitecture.py    # Automated test suite for UE5 UI system
```

---

## 🛠️ ARCHITECTURE VERIFICATION

Run the built-in automated verification script:
```powershell
python Tools/ValidateUIArchitecture.py
```

This verifies 100% compliance across:
1. UE5 project descriptor and engine module declarations
2. All 5 configuration `.ini` files
3. All 17 C++ headers and 16 C++ implementation files (syntax, macros, generated includes)
4. All 11 Widget Blueprints against native `meta = (BindWidget)` properties
5. All XML/SVG UI art and icon assets.
