#pragma once
#include "CoreMinimal.h"
class UCameraComponent {
public:
    void SetupAttachment(void*) {}
    bool bUsePawnControlRotation = false;
    float FieldOfView = 88.0f;
    void SetFieldOfView(float F) { FieldOfView = F; }
    FVector GetComponentLocation() const { return FVector(); }
    FVector GetForwardVector() const { return FVector(1,0,0); }
};
