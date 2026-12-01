#include "Gameplay/StreetLifeVehiclePawn.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/InputComponent.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Gameplay/StreetLifeCharacter.h"
#include "StreetLifePlayerController.h"

AStreetLifeVehiclePawn::AStreetLifeVehiclePawn()
{
	PrimaryActorTick.bCanEverTick = true;

	DrivingCameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("DrivingCameraBoom"));
	if (DrivingCameraBoom)
	{
		DrivingCameraBoom->SetupAttachment(RootComponent);
		DrivingCameraBoom->TargetArmLength = 520.0f;
		DrivingCameraBoom->SocketOffset = FVector(0.0f, 0.0f, 120.0f);
		DrivingCameraBoom->bUsePawnControlRotation = true;
		DrivingCameraBoom->bDoCollisionTest = true;
		DrivingCameraBoom->bEnableCameraLag = true;
		DrivingCameraBoom->CameraLagSpeed = 6.5f;
		DrivingCameraBoom->bEnableCameraRotationLag = true;
		DrivingCameraBoom->CameraRotationLagSpeed = 8.0f;
	}

	DrivingCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("DrivingCamera"));
	if (DrivingCamera && DrivingCameraBoom)
	{
		DrivingCamera->SetupAttachment(DrivingCameraBoom);
		DrivingCamera->bUsePawnControlRotation = false;
	}

	EngineAudioComponent = CreateDefaultSubobject<UAudioComponent>(TEXT("EngineAudioComponent"));

	VehicleDisplayName = FText::FromString(TEXT("Accra Courier Sedan"));
	CurrentSpeedKmh = 0.0f;
	ThrottleInput = 0.0f;
	SteerInput = 0.0f;
	BrakeInput = 0.0f;
	FuelPercent = 0.78f;
	ConditionPercent = 1.0f;
	TelemetryBroadcastTimer = 0.0f;
	CurrentDriver = nullptr;
}

void AStreetLifeVehiclePawn::BeginPlay()
{
	Super::BeginPlay();
	if (EngineAudioComponent && Sound_EngineLoop)
	{
		EngineAudioComponent->SetSound(Sound_EngineLoop);
	}
}

void AStreetLifeVehiclePawn::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	if (!PlayerInputComponent)
	{
		return;
	}

	PlayerInputComponent->BindAxis("MoveForward", this, &AStreetLifeVehiclePawn::ApplyThrottle);
	PlayerInputComponent->BindAxis("MoveRight", this, &AStreetLifeVehiclePawn::ApplySteering);
	PlayerInputComponent->BindAxis("Turn", this, &AStreetLifeVehiclePawn::LookRight);
	PlayerInputComponent->BindAxis("LookUp", this, &AStreetLifeVehiclePawn::LookUp);
	PlayerInputComponent->BindAction("Jump", IE_Pressed, this, &AStreetLifeVehiclePawn::ExitVehicle);
	PlayerInputComponent->BindAction("Interact", IE_Pressed, this, &AStreetLifeVehiclePawn::ExitVehicle);
}

void AStreetLifeVehiclePawn::LookRight(float Value)
{
	if (FMath::Abs(Value) > 0.001f)
	{
		AddControllerYawInput(Value);
	}
}

void AStreetLifeVehiclePawn::LookUp(float Value)
{
	if (FMath::Abs(Value) > 0.001f)
	{
		AddControllerPitchInput(Value);
	}
}

void AStreetLifeVehiclePawn::ApplyThrottle(float Value)
{
	ThrottleInput = FMath::Clamp(Value, -1.0f, 1.0f);
}

void AStreetLifeVehiclePawn::ApplySteering(float Value)
{
	SteerInput = FMath::Clamp(Value, -1.0f, 1.0f);
}

void AStreetLifeVehiclePawn::ApplyBrake(float Value)
{
	BrakeInput = FMath::Clamp(Value, 0.0f, 1.0f);
}

void AStreetLifeVehiclePawn::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (!CurrentDriver)
	{
		return;
	}

	// Smooth longitudinal acceleration / braking / rolling drag
	const float ConditionFactor = FMath::Clamp(ConditionPercent, 0.35f, 1.0f);
	if (FuelPercent > 0.0f && FMath::Abs(ThrottleInput) > 0.05f && BrakeInput < 0.1f)
	{
		const float TargetMax = (ThrottleInput >= 0.0f) ? (MaxSpeedKmh * ConditionFactor) : -32.0f;
		const float Accel = AccelerationRate * ConditionFactor * ThrottleInput;
		CurrentSpeedKmh = FMath::Clamp(CurrentSpeedKmh + Accel * DeltaTime, -32.0f, MaxSpeedKmh * ConditionFactor);

		FuelPercent = FMath::Clamp(FuelPercent - FMath::Abs(ThrottleInput) * FuelConsumptionPerSecAtMaxThrottle * DeltaTime, 0.0f, 1.0f);
	}
	else if (BrakeInput > 0.1f)
	{
		if (CurrentSpeedKmh > 35.0f && Sound_BrakeScreech)
		{
			UGameplayStatics::PlaySoundAtLocation(this, Sound_BrakeScreech, GetActorLocation());
		}
		const float Sign = (CurrentSpeedKmh >= 0.0f) ? 1.0f : -1.0f;
		const float NextMag = FMath::Clamp(FMath::Abs(CurrentSpeedKmh) - BrakeDeceleration * DeltaTime, 0.0f, MaxSpeedKmh);
		CurrentSpeedKmh = NextMag * Sign;
	}
	else
	{
		// Natural rolling resistance
		const float Sign = (CurrentSpeedKmh >= 0.0f) ? 1.0f : -1.0f;
		const float NextMag = FMath::Clamp(FMath::Abs(CurrentSpeedKmh) - 18.0f * DeltaTime, 0.0f, MaxSpeedKmh);
		CurrentSpeedKmh = NextMag * Sign;
	}

	// Smooth speed-dependent steering
	if (FMath::Abs(CurrentSpeedKmh) > 1.5f && FMath::Abs(SteerInput) > 0.02f)
	{
		const float SpeedFactor = FMath::Clamp(FMath::Abs(CurrentSpeedKmh) / 35.0f, 0.25f, 1.0f);
		const float Direction = (CurrentSpeedKmh >= 0.0f) ? 1.0f : -1.0f;
		const float DeltaYaw = SteerInput * SteeringRateDegPerSec * SpeedFactor * Direction * DeltaTime;
		AddActorLocalRotation(FRotator(0.0f, DeltaYaw, 0.0f));
	}

	// Apply world-space displacement (cm/s = km/h * 27.778)
	const float SpeedCmPerSec = CurrentSpeedKmh * 27.778f;
	AddActorWorldOffset(GetActorForwardVector() * SpeedCmPerSec * DeltaTime, true);

	// Dynamic engine audio pitch
	if (EngineAudioComponent)
	{
		const float Pitch = 0.8f + (FMath::Abs(CurrentSpeedKmh) / MaxSpeedKmh) * 1.15f;
		EngineAudioComponent->SetPitchMultiplier(Pitch);
	}

	// Calculate simulated gear (1-5)
	const float AbsSpd = FMath::Abs(CurrentSpeedKmh);
	const int32 Gear = (AbsSpd < 1.0f) ? 0 : FMath::Clamp(1 + FMath::RoundToInt(AbsSpd / 28.0f), 1, 5);
	OnVehicleMotionUpdated(AbsSpd, SteerInput, Gear);

	// Throttled HUD telemetry sync (~20 Hz)
	TelemetryBroadcastTimer += DeltaTime;
	if (TelemetryBroadcastTimer >= 0.05f)
	{
		TelemetryBroadcastTimer = 0.0f;
		OnVehicleTelemetry.Broadcast(AbsSpd, FuelPercent, ConditionPercent);

		AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetController());
		if (PC)
		{
			PC->SetDrivingVehicle(true, AbsSpd, FuelPercent);
		}
	}
}

void AStreetLifeVehiclePawn::EnterVehicle(AStreetLifeCharacter* Driver, AStreetLifePlayerController* PC)
{
	if (!Driver || !PC || CurrentDriver)
	{
		return;
	}

	CurrentDriver = Driver;
	Driver->SetActorHiddenInGame(true);
	Driver->SetActorEnableCollision(false);

	if (Sound_DoorOpen)
	{
		UGameplayStatics::PlaySoundAtLocation(this, Sound_DoorOpen, GetActorLocation());
	}
	if (EngineAudioComponent && Sound_EngineLoop)
	{
		EngineAudioComponent->Play();
	}

	// Smooth camera blend on possession transition
	PC->SetViewTargetWithBlend(this, 0.45f);
	PC->Possess(this);
	PC->SetDrivingVehicle(true, FMath::Abs(CurrentSpeedKmh), FuelPercent);
}

void AStreetLifeVehiclePawn::ExitVehicle()
{
	if (!CurrentDriver)
	{
		return;
	}

	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetController());
	AStreetLifeCharacter* ExitingDriver = CurrentDriver;
	CurrentDriver = nullptr;
	ThrottleInput = 0.0f;
	SteerInput = 0.0f;

	if (EngineAudioComponent)
	{
		EngineAudioComponent->Stop();
	}
	if (Sound_DoorOpen)
	{
		UGameplayStatics::PlaySoundAtLocation(this, Sound_DoorOpen, GetActorLocation());
	}

	const FVector ExitOffset = GetActorLocation() + (GetActorRightVector() * -180.0f) + FVector(0.0f, 0.0f, 40.0f);
	ExitingDriver->SetActorLocation(ExitOffset);
	ExitingDriver->SetActorHiddenInGame(false);
	ExitingDriver->SetActorEnableCollision(true);

	if (PC)
	{
		PC->SetDrivingVehicle(false, 0.0f, FuelPercent);
		PC->Possess(ExitingDriver);
		PC->SetViewTargetWithBlend(ExitingDriver, 0.40f);
	}
}

void AStreetLifeVehiclePawn::Refuel(float AmountPercent)
{
	FuelPercent = FMath::Clamp(FuelPercent + AmountPercent, 0.0f, 1.0f);
}

void AStreetLifeVehiclePawn::ApplyChassisDamage(float DamagePercent)
{
	ConditionPercent = FMath::Clamp(ConditionPercent - DamagePercent, 0.0f, 1.0f);
}

FText AStreetLifeVehiclePawn::GetInteractionPromptText_Implementation() const
{
	return FText::FromString(TEXT("ENTER VEHICLE"));
}

FString AStreetLifeVehiclePawn::GetInteractionKeyLabel_Implementation() const
{
	return TEXT("E");
}

bool AStreetLifeVehiclePawn::CanInteract_Implementation(AActor* Interactor) const
{
	return (CurrentDriver == nullptr) && (Interactor != nullptr);
}

void AStreetLifeVehiclePawn::OnInteract_Implementation(AActor* Interactor, AStreetLifePlayerController* PlayerController)
{
	AStreetLifeCharacter* Char = Cast<AStreetLifeCharacter>(Interactor);
	if (Char && PlayerController)
	{
		EnterVehicle(Char, PlayerController);
	}
}
