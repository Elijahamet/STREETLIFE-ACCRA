#pragma once
#include "CoreMinimal.h"
class UWorld {
public:
    bool LineTraceSingleByChannel(FHitResult&, const FVector&, const FVector&, ECollisionChannel, const FCollisionQueryParams&) { return false; }
    template <typename T> T* SpawnActor() { return nullptr; }
};
