#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Gameplay/StreetLifeGameplayTypes.h"
#include "StreetLifeCharacterAnimInstance.generated.h"

class AStreetLifeCharacter;

UCLASS()
class STREETLIFEACCRA_API UStreetLifeCharacterAnimInstance : public UAnimInstance
{
	GENERATED_BODY()

public:
	UStreetLifeCharacterAnimInstance();

	virtual void NativeInitializeAnimation() override;
	virtual void NativeUpdateAnimation(float DeltaSeconds) override;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	TObjectPtr<AStreetLifeCharacter> OwningCharacter;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	EStreetLifeLocomotionState LocomotionState;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	float GroundSpeed;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	float NormalizedSpeed;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	float DirectionAngle;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	float TurnRate;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	bool bIsInAir;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	bool bIsSprinting;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	bool bIsAccelerating;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|Animation")
	bool bShouldTurnInPlace;
};
