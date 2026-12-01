#pragma once
#include "CoreMinimal.h"
class UCharacterMovementComponent {
public:
    bool bOrientRotationToMovement = true;
    FRotator RotationRate;
    float MaxWalkSpeed = 460.0f;
    float JumpZVelocity = 540.0f;
    float AirControl = 0.35f;
    float GroundFriction = 8.0f;
    float BrakingDecelerationWalking = 1800.0f;
    bool IsFalling() const { return false; }
    FVector GetCurrentAcceleration() const { return FVector(); }
};
