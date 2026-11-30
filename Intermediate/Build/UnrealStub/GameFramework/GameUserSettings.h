#pragma once
#include "CoreMinimal.h"
namespace EWindowMode { enum Type { Fullscreen, WindowedFullscreen, Windowed }; }
class UGameUserSettings {
public:
    bool IsVSyncEnabled() const { return true; }
    int32 GetOverallScalabilityLevel() const { return 2; }
    void SetScreenResolution(FIntPoint) {}
    void SetFullscreenMode(EWindowMode::Type) {}
    void SetVSyncEnabled(bool) {}
    void SetOverallScalabilityLevel(int32) {}
    void ApplySettings(bool) {}
};
