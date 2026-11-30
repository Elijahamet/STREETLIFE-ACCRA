#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameUserSettings.h"
class UEngine {
public:
    UGameUserSettings* GetGameUserSettings() { static UGameUserSettings S; return &S; }
};
extern UEngine* GEngine;
