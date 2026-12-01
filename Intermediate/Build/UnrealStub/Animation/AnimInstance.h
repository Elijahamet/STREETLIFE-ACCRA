#pragma once
#include "CoreMinimal.h"
class APawn;
class UAnimInstance {
public:
    virtual void NativeInitializeAnimation() {}
    virtual void NativeUpdateAnimation(float) {}
    APawn* TryGetPawnOwner() const { return nullptr; }
};
