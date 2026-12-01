#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "Gameplay/StreetLifeInteractableInterface.h"
#include "Sound/SoundBase.h"
#include "StreetLifeVehiclePawn.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UAudioComponent;
class AStreetLifeCharacter;
class AStreetLifePlayerController;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FOnVehicleTelemetrySignature, float, SpeedKmh, float, FuelPercent, float, ConditionPercent);

UCLASS()
class STREETLIFEACCRA_API AStreetLifeVehiclePawn : public APawn, public IStreetLifeInteractableInterface
{
	GENERATED_BODY()

public:
	AStreetLifeVehiclePawn();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

	// Vehicle Controls
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vehicle")
	void ApplyThrottle(float Value);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vehicle")
	void ApplySteering(float Value);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vehicle")
	void ApplyBrake(float Value);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vehicle")
	void EnterVehicle(AStreetLifeCharacter* Driver, AStreetLifePlayerController* PC);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vehicle")
	void ExitVehicle();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vehicle")
	void Refuel(float AmountPercent);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vehicle")
	void ApplyChassisDamage(float DamagePercent);

	// IStreetLifeInteractableInterface
	virtual FText GetInteractionPromptText_Implementation() const override;
	virtual FString GetInteractionKeyLabel_Implementation() const override;
	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual void OnInteract_Implementation(AActor* Interactor, AStreetLifePlayerController* PlayerController) override;

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Vehicle")
	FOnVehicleTelemetrySignature OnVehicleTelemetry;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<USpringArmComponent> DrivingCameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCameraComponent> DrivingCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Audio")
	TObjectPtr<UAudioComponent> EngineAudioComponent;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vehicle")
	FText VehicleDisplayName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vehicle")
	float MaxSpeedKmh = 135.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vehicle")
	float AccelerationRate = 55.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vehicle")
	float BrakeDeceleration = 95.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vehicle")
	float SteeringRateDegPerSec = 82.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vehicle")
	float FuelConsumptionPerSecAtMaxThrottle = 0.008f;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_EngineLoop;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_BrakeScreech;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_DoorOpen;

	UFUNCTION(BlueprintImplementableEvent, Category = "StreetLife|Vehicle")
	void OnVehicleMotionUpdated(float SpeedKmh, float SteerInput, int32 GearNumber);

private:
	float CurrentSpeedKmh;
	float ThrottleInput;
	float SteerInput;
	float BrakeInput;
	float FuelPercent;
	float ConditionPercent;
	float TelemetryBroadcastTimer;

	UPROPERTY()
	TObjectPtr<AStreetLifeCharacter> CurrentDriver;

	void LookRight(float Value);
	void LookUp(float Value);
};
