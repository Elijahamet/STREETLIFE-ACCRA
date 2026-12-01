#pragma once
#include "CoreMinimal.h"
class USaveGame;
class USoundBase;
class UWorld;
namespace UGameplayStatics {
    inline USaveGame* CreateSaveGameObject(void*) { return nullptr; }
    inline bool SaveGameToSlot(USaveGame*, const FString&, int32) { return true; }
    inline USaveGame* LoadGameFromSlot(const FString&, int32) { return nullptr; }
    inline bool DoesSaveGameExist(const FString&, int32) { return true; }
    inline void SetGamePaused(UWorld*, bool) {}
    inline void OpenLevel(UWorld*, FName) {}
    inline void PlaySound2D(const void*, USoundBase*) {}
    inline void PlaySoundAtLocation(const void*, USoundBase*, const FVector&) {}
}
