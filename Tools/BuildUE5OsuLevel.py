"""
Unreal Engine 5 Editor Python Utility Script
Run inside UE 5.4+ (Tools -> Execute Python Script) to generate and save
/Game/Maps/MAP_AccraCity_Central.umap with daytime sunlight, sky atmosphere,
PlayerStart, WorldAtmosphere, and Osu Neighbourhood Builder.
"""

def build_accra_level_in_ue_editor():
    import unreal  # Only available inside Unreal Editor Python runtime

    level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    map_path = "/Game/Maps/MAP_AccraCity_Central"
    level_sub.new_level(map_path)

    # 1. Daytime Sunlight & Atmospheric Sky Rig
    sun = actor_sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1200), unreal.Rotator(-42, -35, 0))
    sun.set_actor_label("SunLight_Accra")
    actor_sub.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    actor_sub.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 800))
    actor_sub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 200))

    # 2. PlayerStart on Oxford Street sidewalk
    start = actor_sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-380, -400, 120), unreal.Rotator(0, 25, 0))
    start.set_actor_label("PlayerStart_Osu")

    # 3. Native C++ Osu Neighbourhood & Dynamic Day/Night Atmosphere
    builder_cls = unreal.load_class(None, "/Script/StreetLifeAccra.StreetLifeNeighbourhoodBuilder")
    if builder_cls:
        actor_sub.spawn_actor_from_class(builder_cls, unreal.Vector(0, 0, 0))

    atmo_cls = unreal.load_class(None, "/Script/StreetLifeAccra.StreetLifeWorldAtmosphere")
    if atmo_cls:
        actor_sub.spawn_actor_from_class(atmo_cls, unreal.Vector(0, 0, 400))

    level_sub.save_current_level()
    unreal.log("STREETLIFE: ACCRA — Saved /Game/Maps/MAP_AccraCity_Central successfully!")


if __name__ == "__main__":
    build_accra_level_in_ue_editor()
