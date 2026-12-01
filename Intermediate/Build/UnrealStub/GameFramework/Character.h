#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
class UCharacterMovementComponent;
class AController;
class ACharacter : public APawn {
public:
    virtual void Landed(const FHitResult&) {}
    virtual float TakeDamage(float, struct FDamageEvent const&, AController*, AActor*) { return 0.0f; }
    void Jump() {}
    UCharacterMovementComponent* GetCharacterMovement() const { return nullptr; }
};
