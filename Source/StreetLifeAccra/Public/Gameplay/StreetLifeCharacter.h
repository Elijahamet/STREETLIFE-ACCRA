#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Gameplay/StreetLifeGameplayTypes.h"
#include "Sound/SoundBase.h"
#include "StreetLifeCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class AActor;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnCharacterVitalsChangedSignature, float, HealthPercent, float, StaminaPercent);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnLocomotionStateChangedSignature, const FStreetLifeAnimSyncData&, AnimData);

UCLASS()
class STREETLIFEACCRA_API AStreetLifeCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AStreetLifeCharacter();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;
	virtual float TakeDamage(float DamageAmount, struct FDamageEvent const& DamageEvent, class AController* EventInstigator, AActor* DamageCauser) override;
	virtual void Landed(const FHitResult& Hit) override;

	// Movement & Camera Input Handlers
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Movement")
	void MoveForward(float Value);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Movement")
	void MoveRight(float Value);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Camera")
	void TurnAtRate(float Value);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Camera")
	void LookUpAtRate(float Value);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Movement")
	void StartSprint();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Movement")
	void StopSprint();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Movement")
	void TryJump();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Interaction")
	void TryInteract();

	// Gameplay Integration API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vitals")
	void RestoreHealth(float Amount);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vitals")
	void RestoreStamina(float Amount);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Animation")
	FStreetLifeAnimSyncData GetAnimSyncData() const { return AnimSyncData; }

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Camera")
	void RefreshCameraSettings();

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnCharacterVitalsChangedSignature OnVitalsChanged;

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnLocomotionStateChangedSignature OnLocomotionChanged;

protected:
	// Third-Person Over-The-Shoulder Camera Rig (wall-collision & lag enabled)
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<USpringArmComponent> CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCameraComponent> FollowCamera;

	// Vitals & Stamina Tuning
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vitals")
	float MaxHealth = 100.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vitals")
	float MaxStamina = 100.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vitals")
	float SprintStaminaDrainPerSec = 18.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vitals")
	float JumpStaminaCost = 14.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vitals")
	float StaminaRegenPerSec = 14.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Vitals")
	float StaminaRegenDelay = 1.25f;

	// Movement Speeds
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Movement")
	float WalkSpeed = 220.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Movement")
	float RunSpeed = 460.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Movement")
	float SprintSpeed = 680.0f;

	// Camera Smoothing
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Camera")
	float DefaultFOV = 88.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Camera")
	float SprintFOV = 96.0f;

	// Interaction Range
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|Interaction")
	float InteractionDistance = 280.0f;

	// Audio Cues (Assign in Blueprint Character Defaults)
	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_Footstep;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_Jump;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_Land;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_LowHealth;

	// Blueprint Hooks for AnimBP / VFX
	UFUNCTION(BlueprintImplementableEvent, Category = "StreetLife|Animation")
	void OnFootstepTriggered(float CurrentSpeed);

private:
	float CurrentHealth;
	float CurrentStamina;
	float StaminaRecoveryCooldown;
	float CachedMouseSensitivity;
	bool bInvertLookY;
	bool bWantsSprint;
	float LandingRecoveryTimer;
	float FootstepTimer;
	float LastBroadcastHealthPct;
	float LastBroadcastStaminaPct;
	float InteractionScanTimer;

	UPROPERTY()
	TObjectPtr<AActor> FocusedInteractable;

	FStreetLifeAnimSyncData AnimSyncData;

	void UpdateStaminaAndVitals(float DeltaTime);
	void UpdateLocomotionAndFootsteps(float DeltaTime);
	void UpdateCameraSmoothing(float DeltaTime);
	void ScanForInteractables();
	void PushVitalsToController(bool bForce = false);
};
