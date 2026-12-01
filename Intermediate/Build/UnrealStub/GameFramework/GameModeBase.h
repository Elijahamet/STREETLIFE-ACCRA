#pragma once
#include "CoreMinimal.h"
class APlayerController;
class AGameModeBase {
public:
    virtual void BeginPlay() {}
    void* PlayerControllerClass = nullptr;
    void* DefaultPawnClass = nullptr;
};
