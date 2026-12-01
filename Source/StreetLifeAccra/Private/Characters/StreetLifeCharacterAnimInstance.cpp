#include "Characters/StreetLifeCharacterAnimInstance.h"
#include "Gameplay/StreetLifeCharacter.h"

UStreetLifeCharacterAnimInstance::UStreetLifeCharacterAnimInstance()
{
	LocomotionState = EStreetLifeLocomotionState::Idle;
	GroundSpeed = 0.0f;
	NormalizedSpeed = 0.0f;
	DirectionAngle = 0.0f;
	TurnRate = 0.0f;
	bIsInAir = false;
	bIsSprinting = false;
	bIsAccelerating = false;
	bShouldTurnInPlace = false;
	OwningCharacter = nullptr;
}

void UStreetLifeCharacterAnimInstance::NativeInitializeAnimation()
{
	Super::NativeInitializeAnimation();
	OwningCharacter = Cast<AStreetLifeCharacter>(TryGetPawnOwner());
}

void UStreetLifeCharacterAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);

	if (!OwningCharacter)
	{
		OwningCharacter = Cast<AStreetLifeCharacter>(TryGetPawnOwner());
	}

	if (!OwningCharacter)
	{
		return;
	}

	const FStreetLifeAnimSyncData Sync = OwningCharacter->GetAnimSyncData();
	LocomotionState = Sync.LocomotionState;
	GroundSpeed = Sync.GroundSpeed;
	NormalizedSpeed = Sync.NormalizedSpeed;
	DirectionAngle = Sync.DirectionAngle;
	TurnRate = Sync.TurnRate;
	bIsInAir = Sync.bIsInAir;
	bIsSprinting = Sync.bIsSprinting;
	bIsAccelerating = Sync.bIsAccelerating;
	bShouldTurnInPlace = (!bIsInAir && GroundSpeed < 5.0f && FMath::Abs(TurnRate) > 15.0f);
}
