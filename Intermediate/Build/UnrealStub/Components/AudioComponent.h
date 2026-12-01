#pragma once
#include "CoreMinimal.h"
class USoundBase;
class UAudioComponent {
public:
    void SetSound(USoundBase*) {}
    void Play(float = 0.0f) {}
    void Stop() {}
    void SetPitchMultiplier(float) {}
};
