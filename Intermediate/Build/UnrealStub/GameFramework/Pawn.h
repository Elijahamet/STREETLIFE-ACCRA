#pragma once
#include "CoreMinimal.h"
class AController;
class UInputComponent;
class APawn : public AActor {
public:
    virtual void SetupPlayerInputComponent(UInputComponent*) {}
    void AddMovementInput(const FVector&, float = 1.0f) {}
    void AddControllerYawInput(float) {}
    void AddControllerPitchInput(float) {}
    FVector GetVelocity() const { return FVector(); }
    AController* GetController() const { return nullptr; }
    AController* Controller = nullptr;
    bool bUseControllerRotationPitch = false;
    bool bUseControllerRotationYaw = false;
    bool bUseControllerRotationRoll = false;
};
