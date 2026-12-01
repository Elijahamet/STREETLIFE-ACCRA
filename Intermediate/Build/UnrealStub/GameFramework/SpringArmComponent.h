#pragma once
#include "CoreMinimal.h"
class USpringArmComponent {
public:
    void SetupAttachment(void*) {}
    float TargetArmLength = 300.0f;
    FVector SocketOffset;
    bool bUsePawnControlRotation = true;
    bool bDoCollisionTest = true;
    bool bEnableCameraLag = true;
    float CameraLagSpeed = 9.0f;
    bool bEnableCameraRotationLag = true;
    float CameraRotationLagSpeed = 12.0f;
};
