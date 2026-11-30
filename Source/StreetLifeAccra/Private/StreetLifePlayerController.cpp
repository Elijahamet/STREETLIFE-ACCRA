#include "StreetLifePlayerController.h"
#include "Blueprint/UserWidget.h"
#include "Kismet/GameplayStatics.h"
#include "Components/InputComponent.h"
#include "UI/StreetLifeHUDWidget.h"
#include "UI/StreetLifePauseMenuWidget.h"
#include "UI/StreetLifeWorldMapWidget.h"
#include "UI/StreetLifeInventoryWidget.h"
#include "UI/StreetLifeMissionWidget.h"

AStreetLifePlayerController::AStreetLifePlayerController()
{
	bShowMouseCursor = false;
	CurrentHealth = 1.0f;
	CurrentStamina = 1.0f;
	bIsDrivingVehicle = false;
	VehicleSpeedKmh = 0.0f;
	VehicleFuel = 0.85f;
}

void AStreetLifePlayerController::BeginPlay()
{
	Super::BeginPlay();

	// Spawn in-game HUD
	if (HUDWidgetClass)
	{
		ActiveHUDWidget = CreateWidget<UStreetLifeHUDWidget>(this, HUDWidgetClass);
		if (ActiveHUDWidget)
		{
			ActiveHUDWidget->AddToViewport(0);
		}
	}

	SetInputMode(FInputModeGameOnly());
}

void AStreetLifePlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	if (InputComponent)
	{
		InputComponent->BindAction("PauseGame", IE_Pressed, this, &AStreetLifePlayerController::TogglePauseMenu);
		InputComponent->BindAction("ToggleMap", IE_Pressed, this, &AStreetLifePlayerController::ToggleWorldMap);
		InputComponent->BindAction("ToggleInventory", IE_Pressed, this, &AStreetLifePlayerController::ToggleInventory);
		InputComponent->BindAction("ToggleMissions", IE_Pressed, this, &AStreetLifePlayerController::ToggleMissions);
	}
}

void AStreetLifePlayerController::SetUIMode(bool bEnableUI, UUserWidget* FocusWidget)
{
	bShowMouseCursor = bEnableUI;
	if (bEnableUI)
	{
		FInputModeGameAndUI InputMode;
		if (FocusWidget)
		{
			InputMode.SetWidgetToFocus(FocusWidget->TakeWidget());
		}
		InputMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		SetInputMode(InputMode);
	}
	else
	{
		SetInputMode(FInputModeGameOnly());
	}
}

void AStreetLifePlayerController::TogglePauseMenu()
{
	if (ActivePauseMenuWidget && ActivePauseMenuWidget->IsInViewport())
	{
		ActivePauseMenuWidget->RemoveFromParent();
		UGameplayStatics::SetGamePaused(GetWorld(), false);
		SetUIMode(false);
	}
	else
	{
		CloseAllModalMenus();
		if (!ActivePauseMenuWidget && PauseMenuWidgetClass)
		{
			ActivePauseMenuWidget = CreateWidget<UStreetLifePauseMenuWidget>(this, PauseMenuWidgetClass);
		}
		if (ActivePauseMenuWidget)
		{
			ActivePauseMenuWidget->AddToViewport(100);
			UGameplayStatics::SetGamePaused(GetWorld(), true);
			SetUIMode(true, ActivePauseMenuWidget);
		}
	}
}

void AStreetLifePlayerController::ToggleWorldMap()
{
	if (ActiveWorldMapWidget && ActiveWorldMapWidget->IsInViewport())
	{
		ActiveWorldMapWidget->RemoveFromParent();
		SetUIMode(false);
	}
	else
	{
		CloseAllModalMenus();
		if (!ActiveWorldMapWidget && WorldMapWidgetClass)
		{
			ActiveWorldMapWidget = CreateWidget<UStreetLifeWorldMapWidget>(this, WorldMapWidgetClass);
		}
		if (ActiveWorldMapWidget)
		{
			ActiveWorldMapWidget->AddToViewport(50);
			SetUIMode(true, ActiveWorldMapWidget);
		}
	}
}

void AStreetLifePlayerController::ToggleInventory()
{
	if (ActiveInventoryWidget && ActiveInventoryWidget->IsInViewport())
	{
		ActiveInventoryWidget->RemoveFromParent();
		SetUIMode(false);
	}
	else
	{
		CloseAllModalMenus();
		if (!ActiveInventoryWidget && InventoryWidgetClass)
		{
			ActiveInventoryWidget = CreateWidget<UStreetLifeInventoryWidget>(this, InventoryWidgetClass);
		}
		if (ActiveInventoryWidget)
		{
			ActiveInventoryWidget->AddToViewport(50);
			SetUIMode(true, ActiveInventoryWidget);
		}
	}
}

void AStreetLifePlayerController::ToggleMissions()
{
	if (ActiveMissionWidget && ActiveMissionWidget->IsInViewport())
	{
		ActiveMissionWidget->RemoveFromParent();
		SetUIMode(false);
	}
	else
	{
		CloseAllModalMenus();
		if (!ActiveMissionWidget && MissionWidgetClass)
		{
			ActiveMissionWidget = CreateWidget<UStreetLifeMissionWidget>(this, MissionWidgetClass);
		}
		if (ActiveMissionWidget)
		{
			ActiveMissionWidget->AddToViewport(50);
			SetUIMode(true, ActiveMissionWidget);
		}
	}
}

void AStreetLifePlayerController::CloseAllModalMenus()
{
	if (ActivePauseMenuWidget && ActivePauseMenuWidget->IsInViewport())
	{
		ActivePauseMenuWidget->RemoveFromParent();
		UGameplayStatics::SetGamePaused(GetWorld(), false);
	}
	if (ActiveWorldMapWidget && ActiveWorldMapWidget->IsInViewport())
	{
		ActiveWorldMapWidget->RemoveFromParent();
	}
	if (ActiveInventoryWidget && ActiveInventoryWidget->IsInViewport())
	{
		ActiveInventoryWidget->RemoveFromParent();
	}
	if (ActiveMissionWidget && ActiveMissionWidget->IsInViewport())
	{
		ActiveMissionWidget->RemoveFromParent();
	}
	SetUIMode(false);
}

void AStreetLifePlayerController::ShowInteractionPrompt(const FText& PromptAction, const FString& KeyBinding)
{
	FText Formatted = FText::Format(FText::FromString(TEXT("[{0}] {1}")), FText::FromString(KeyBinding), PromptAction);
	OnInteractionPromptChanged.Broadcast(Formatted);
}

void AStreetLifePlayerController::ClearInteractionPrompt()
{
	OnInteractionPromptChanged.Broadcast(FText::GetEmpty());
}

void AStreetLifePlayerController::UpdatePlayerStats(float NewHealth, float NewStamina)
{
	CurrentHealth = FMath::Clamp(NewHealth, 0.0f, 1.0f);
	CurrentStamina = FMath::Clamp(NewStamina, 0.0f, 1.0f);
	OnPlayerStatsChanged.Broadcast(CurrentHealth, CurrentStamina);
}

void AStreetLifePlayerController::SetDrivingVehicle(bool bDriving, float SpeedKmh, float FuelPercent)
{
	bIsDrivingVehicle = bDriving;
	VehicleSpeedKmh = SpeedKmh;
	VehicleFuel = FMath::Clamp(FuelPercent, 0.0f, 1.0f);
	OnVehicleStateChanged.Broadcast(bIsDrivingVehicle, VehicleSpeedKmh, VehicleFuel);
}
