#pragma once

#include "CoreMinimal.h"
#include "StreetLifeGameplayTypes.generated.h"

UENUM(BlueprintType)
enum class EStreetLifeLocomotionState : uint8
{
	Idle          UMETA(DisplayName = "Idle"),
	Walking       UMETA(DisplayName = "Walking"),
	Running       UMETA(DisplayName = "Running"),
	Sprinting     UMETA(DisplayName = "Sprinting"),
	Jumping       UMETA(DisplayName = "Jumping"),
	Falling       UMETA(DisplayName = "Falling"),
	Landing       UMETA(DisplayName = "Landing"),
	TurningInPlace UMETA(DisplayName = "Turning In Place")
};

UENUM(BlueprintType)
enum class EStreetLifeWeatherState : uint8
{
	ClearTropical UMETA(DisplayName = "Clear Tropical"),
	HumidHaze     UMETA(DisplayName = "Humid Sunset Haze"),
	Overcast      UMETA(DisplayName = "Overcast"),
	TropicalRain  UMETA(DisplayName = "Tropical Rain")
};

USTRUCT(BlueprintType)
struct FStreetLifeAnimSyncData
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	EStreetLifeLocomotionState LocomotionState = EStreetLifeLocomotionState::Idle;

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	float GroundSpeed = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	float NormalizedSpeed = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	float DirectionAngle = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	float TurnRate = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	bool bIsInAir = false;

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	bool bIsAccelerating = false;

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	bool bIsSprinting = false;
};
