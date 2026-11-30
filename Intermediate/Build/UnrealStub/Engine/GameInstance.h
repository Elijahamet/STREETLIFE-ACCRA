#pragma once
#include "CoreMinimal.h"
class UWorld;
class UGameInstance {
public:
    virtual void Init() {}
    UWorld* GetWorld() const { return nullptr; }
};
