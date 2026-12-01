#include "Gameplay/StreetLifeCharacter.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/InputComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "StreetLifeGameInstance.h"
#include "StreetLifePlayerController.h"
#include "Gameplay/StreetLifeInteractableInterface.h"

AStreetLifeCharacter::AStreetLifeCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	// Grounded movement tuning to eliminate foot-sliding
	UCharacterMovementComponent* MoveComp = GetCharacterMovement();
	if (MoveComp)
	{
		MoveComp->bOrientRotationToMovement = true;
		MoveComp->RotationRate = FRotator(0.0f, 520.0f, 0.0f);
		MoveComp->MaxWalkSpeed = RunSpeed;
		MoveComp->JumpZVelocity = 540.0f;
		MoveComp->AirControl = 0.35f;
		MoveComp->GroundFriction = 8.0f;
		MoveComp->BrakingDecelerationWalking = 1800.0f;
	}

	// Third-person over-the-shoulder camera rig with collision & lag
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	if (CameraBoom)
	{
		CameraBoom->SetupAttachment(RootComponent);
		CameraBoom->TargetArmLength = 290.0f;
		CameraBoom->SocketOffset = FVector(0.0f, 52.0f, 68.0f);
		CameraBoom->bUsePawnControlRotation = true;
		CameraBoom->bDoCollisionTest = true;
		CameraBoom->bEnableCameraLag = true;
		CameraBoom->CameraLagSpeed = 9.0f;
		CameraBoom->bEnableCameraRotationLag = true;
		CameraBoom->CameraRotationLagSpeed = 14.0f;
	}

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	if (FollowCamera && CameraBoom)
	{
		FollowCamera->SetupAttachment(CameraBoom);
		FollowCamera->bUsePawnControlRotation = false;
		FollowCamera->SetFieldOfView(DefaultFOV);
	}

	CurrentHealth = MaxHealth;
	CurrentStamina = MaxStamina;
	StaminaRecoveryCooldown = 0.0f;
	CachedMouseSensitivity = 1.0f;
	bInvertLookY = false;
	bWantsSprint = false;
	LandingRecoveryTimer = 0.0f;
	FootstepTimer = 0.0f;
	InteractionScanTimer = 0.0f;
	LastBroadcastHealthPct = 1.0f;
	LastBroadcastStaminaPct = 1.0f;
	FocusedInteractable = nullptr;
}

void AStreetLifeCharacter::BeginPlay()
{
	Super::BeginPlay();
	RefreshCameraSettings();
	PushVitalsToController(true);
}

void AStreetLifeCharacter::RefreshCameraSettings()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		FStreetLifeSavedSettings Saved = GI->GetSettings();
		CachedMouseSensitivity = FMath::Clamp(Saved.MouseSensitivity * 1.6f, 0.2f, 3.0f);
		bInvertLookY = Saved.bInvertCameraY;
	}
}

void AStreetLifeCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	if (!PlayerInputComponent)
	{
		return;
	}

	PlayerInputComponent->BindAxis("MoveForward", this, &AStreetLifeCharacter::MoveForward);
	PlayerInputComponent->BindAxis("MoveRight", this, &AStreetLifeCharacter::MoveRight);
	PlayerInputComponent->BindAxis("Turn", this, &AStreetLifeCharacter::TurnAtRate);
	PlayerInputComponent->BindAxis("LookUp", this, &AStreetLifeCharacter::LookUpAtRate);

	PlayerInputComponent->BindAction("Jump", IE_Pressed, this, &AStreetLifeCharacter::TryJump);
	PlayerInputComponent->BindAction("Sprint", IE_Pressed, this, &AStreetLifeCharacter::StartSprint);
	PlayerInputComponent->BindAction("Sprint", IE_Released, this, &AStreetLifeCharacter::StopSprint);
	PlayerInputComponent->BindAction("Interact", IE_Pressed, this, &AStreetLifeCharacter::TryInteract);
}

void AStreetLifeCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	UpdateStaminaAndVitals(DeltaTime);
	UpdateLocomotionAndFootsteps(DeltaTime);
	UpdateCameraSmoothing(DeltaTime);

	// Interaction scan throttled to 10 Hz for performance
	InteractionScanTimer += DeltaTime;
	if (InteractionScanTimer >= 0.10f)
	{
		InteractionScanTimer = 0.0f;
		ScanForInteractables();
	}
}

void AStreetLifeCharacter::MoveForward(float Value)
{
	if (Controller && FMath::Abs(Value) > 0.01f)
	{
		const FRotator ControlRot = Controller->GetControlRotation();
		const FRotator YawRot(0.0f, ControlRot.Yaw, 0.0f);
		const FVector ForwardDir = YawRot.Vector();
		AddMovementInput(ForwardDir, Value);
	}
}

void AStreetLifeCharacter::MoveRight(float Value)
{
	if (Controller && FMath::Abs(Value) > 0.01f)
	{
		const FRotator ControlRot = Controller->GetControlRotation();
		const FRotator YawRot(0.0f, ControlRot.Yaw, 0.0f);
		const FVector RightDir = FVector::CrossProduct(FVector::UpVector, YawRot.Vector());
		AddMovementInput(RightDir, Value);
	}
}

void AStreetLifeCharacter::TurnAtRate(float Value)
{
	if (FMath::Abs(Value) > 0.001f)
	{
		AddControllerYawInput(Value * CachedMouseSensitivity);
	}
}

void AStreetLifeCharacter::LookUpAtRate(float Value)
{
	if (FMath::Abs(Value) > 0.001f)
	{
		const float Sign = bInvertLookY ? -1.0f : 1.0f;
		AddControllerPitchInput(Value * CachedMouseSensitivity * Sign);
	}
}

void AStreetLifeCharacter::StartSprint()
{
	if (CurrentStamina > 5.0f)
	{
		bWantsSprint = true;
	}
}

void AStreetLifeCharacter::StopSprint()
{
	bWantsSprint = false;
}

void AStreetLifeCharacter::TryJump()
{
	UCharacterMovementComponent* MoveComp = GetCharacterMovement();
	if (MoveComp && !MoveComp->IsFalling() && CurrentStamina >= JumpStaminaCost)
	{
		CurrentStamina = FMath::Clamp(CurrentStamina - JumpStaminaCost, 0.0f, MaxStamina);
		StaminaRecoveryCooldown = StaminaRegenDelay;
		Jump();

		if (Sound_Jump)
		{
			UGameplayStatics::PlaySoundAtLocation(this, Sound_Jump, GetActorLocation());
		}
		PushVitalsToController(true);
	}
}

void AStreetLifeCharacter::Landed(const FHitResult& Hit)
{
	Super::Landed(Hit);
	LandingRecoveryTimer = 0.22f;
	if (Sound_Land)
	{
		UGameplayStatics::PlaySoundAtLocation(this, Sound_Land, GetActorLocation());
	}
}

float AStreetLifeCharacter::TakeDamage(float DamageAmount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	const float ActualDamage = Super::TakeDamage(DamageAmount, DamageEvent, EventInstigator, DamageCauser);
	if (ActualDamage > 0.0f)
	{
		CurrentHealth = FMath::Clamp(CurrentHealth - ActualDamage, 0.0f, MaxHealth);
		if (CurrentHealth / MaxHealth < 0.25f && Sound_LowHealth)
		{
			UGameplayStatics::PlaySound2D(this, Sound_LowHealth);
		}
		PushVitalsToController(true);
	}
	return ActualDamage;
}

void AStreetLifeCharacter::RestoreHealth(float Amount)
{
	CurrentHealth = FMath::Clamp(CurrentHealth + Amount, 0.0f, MaxHealth);
	PushVitalsToController(true);
}

void AStreetLifeCharacter::RestoreStamina(float Amount)
{
	CurrentStamina = FMath::Clamp(CurrentStamina + Amount, 0.0f, MaxStamina);
	PushVitalsToController(true);
}

void AStreetLifeCharacter::UpdateStaminaAndVitals(float DeltaTime)
{
	UCharacterMovementComponent* MoveComp = GetCharacterMovement();
	const float HorizontalSpeed = GetVelocity().Size2D();
	const bool bActuallySprinting = bWantsSprint && HorizontalSpeed > (RunSpeed * 0.8f) && MoveComp && !MoveComp->IsFalling();

	if (bActuallySprinting)
	{
		CurrentStamina = FMath::Clamp(CurrentStamina - SprintStaminaDrainPerSec * DeltaTime, 0.0f, MaxStamina);
		StaminaRecoveryCooldown = StaminaRegenDelay;
		if (CurrentStamina <= 0.1f)
		{
			bWantsSprint = false;
		}
		if (MoveComp)
		{
			MoveComp->MaxWalkSpeed = SprintSpeed;
		}
	}
	else
	{
		if (MoveComp)
		{
			MoveComp->MaxWalkSpeed = RunSpeed;
		}

		if (StaminaRecoveryCooldown > 0.0f)
		{
			StaminaRecoveryCooldown -= DeltaTime;
		}
		else if (CurrentStamina < MaxStamina)
		{
			CurrentStamina = FMath::Clamp(CurrentStamina + StaminaRegenPerSec * DeltaTime, 0.0f, MaxStamina);
		}
	}

	PushVitalsToController(false);
}

void AStreetLifeCharacter::UpdateLocomotionAndFootsteps(float DeltaTime)
{
	UCharacterMovementComponent* MoveComp = GetCharacterMovement();
	const FVector Vel = GetVelocity();
	const float Speed2D = Vel.Size2D();
	const bool bInAir = MoveComp ? MoveComp->IsFalling() : false;

	if (LandingRecoveryTimer > 0.0f)
	{
		LandingRecoveryTimer -= DeltaTime;
	}

	AnimSyncData.GroundSpeed = Speed2D;
	AnimSyncData.NormalizedSpeed = FMath::Clamp(Speed2D / SprintSpeed, 0.0f, 1.0f);
	AnimSyncData.bIsInAir = bInAir;
	AnimSyncData.bIsSprinting = bWantsSprint && Speed2D > RunSpeed;
	AnimSyncData.bIsAccelerating = MoveComp ? (MoveComp->GetCurrentAcceleration().Size2D() > 5.0f) : false;

	if (bInAir)
	{
		AnimSyncData.LocomotionState = (Vel.Z > 40.0f) ? EStreetLifeLocomotionState::Jumping : EStreetLifeLocomotionState::Falling;
	}
	else if (LandingRecoveryTimer > 0.0f)
	{
		AnimSyncData.LocomotionState = EStreetLifeLocomotionState::Landing;
	}
	else if (Speed2D < 12.0f)
	{
		AnimSyncData.LocomotionState = EStreetLifeLocomotionState::Idle;
	}
	else if (Speed2D < WalkSpeed + 40.0f)
	{
		AnimSyncData.LocomotionState = EStreetLifeLocomotionState::Walking;
	}
	else if (bWantsSprint && Speed2D > RunSpeed + 25.0f)
	{
		AnimSyncData.LocomotionState = EStreetLifeLocomotionState::Sprinting;
	}
	else
	{
		AnimSyncData.LocomotionState = EStreetLifeLocomotionState::Running;
	}

	OnLocomotionChanged.Broadcast(AnimSyncData);

	// Synchronized cadence footstep audio & blueprint trigger
	if (!bInAir && Speed2D > 35.0f)
	{
		const float StepInterval = FMath::Clamp(190.0f / Speed2D, 0.24f, 0.58f);
		FootstepTimer += DeltaTime;
		if (FootstepTimer >= StepInterval)
		{
			FootstepTimer = 0.0f;
			OnFootstepTriggered(Speed2D);
			if (Sound_Footstep)
			{
				UGameplayStatics::PlaySoundAtLocation(this, Sound_Footstep, GetActorLocation());
			}
		}
	}
	else
	{
		FootstepTimer = 0.0f;
	}
}

void AStreetLifeCharacter::UpdateCameraSmoothing(float DeltaTime)
{
	if (FollowCamera)
	{
		const float TargetFOV = AnimSyncData.bIsSprinting ? SprintFOV : DefaultFOV;
		const float NewFOV = FMath::FInterpTo(FollowCamera->FieldOfView, TargetFOV, DeltaTime, 6.0f);
		FollowCamera->SetFieldOfView(NewFOV);
	}
}

void AStreetLifeCharacter::ScanForInteractables()
{
	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetController());
	if (!PC || !FollowCamera || !GetWorld())
	{
		return;
	}

	const FVector TraceStart = FollowCamera->GetComponentLocation();
	const FVector TraceEnd = TraceStart + (FollowCamera->GetForwardVector() * (InteractionDistance + 240.0f));

	FHitResult HitResult;
	FCollisionQueryParams Params;
	Params.AddIgnoredActor(this);

	AActor* NewTarget = nullptr;
	if (GetWorld()->LineTraceSingleByChannel(HitResult, TraceStart, TraceEnd, ECC_Visibility, Params))
	{
		AActor* HitActor = HitResult.GetActor();
		if (HitActor && HitActor->Implements<UStreetLifeInteractableInterface>())
		{
			if (IStreetLifeInteractableInterface::Execute_CanInteract(HitActor, this))
			{
				NewTarget = HitActor;
			}
		}
	}

	if (NewTarget != FocusedInteractable)
	{
		FocusedInteractable = NewTarget;
		if (FocusedInteractable)
		{
			const FText Prompt = IStreetLifeInteractableInterface::Execute_GetInteractionPromptText(FocusedInteractable);
			const FString KeyLbl = IStreetLifeInteractableInterface::Execute_GetInteractionKeyLabel(FocusedInteractable);
			PC->ShowInteractionPrompt(Prompt, KeyLbl);
		}
		else
		{
			PC->ClearInteractionPrompt();
		}
	}
}

void AStreetLifeCharacter::TryInteract()
{
	if (FocusedInteractable && FocusedInteractable->Implements<UStreetLifeInteractableInterface>())
	{
		AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetController());
		if (IStreetLifeInteractableInterface::Execute_CanInteract(FocusedInteractable, this))
		{
			IStreetLifeInteractableInterface::Execute_OnInteract(FocusedInteractable, this, PC);
		}
	}
}

void AStreetLifeCharacter::PushVitalsToController(bool bForce)
{
	const float HealthPct = MaxHealth > 0.0f ? (CurrentHealth / MaxHealth) : 0.0f;
	const float StaminaPct = MaxStamina > 0.0f ? (CurrentStamina / MaxStamina) : 0.0f;

	if (bForce || FMath::Abs(HealthPct - LastBroadcastHealthPct) >= 0.005f || FMath::Abs(StaminaPct - LastBroadcastStaminaPct) >= 0.005f)
	{
		LastBroadcastHealthPct = HealthPct;
		LastBroadcastStaminaPct = StaminaPct;
		OnVitalsChanged.Broadcast(HealthPct, StaminaPct);

		AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetController());
		if (PC)
		{
			PC->UpdatePlayerStats(HealthPct, StaminaPct);
		}
	}
}
