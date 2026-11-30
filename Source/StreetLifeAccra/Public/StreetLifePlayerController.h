#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifePlayerController.generated.h"

class UStreetLifeHUDWidget;
class UStreetLifePauseMenuWidget;
class UStreetLifeWorldMapWidget;
class UStreetLifeInventoryWidget;
class UStreetLifeMissionWidget;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnInteractionPromptChangedSignature, const FText&, PromptText);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnPlayerStatsChangedSignature, float, HealthPercent, float, StaminaPercent);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FOnVehicleStateChangedSignature, bool, bIsDriving, float, SpeedKmh, float, FuelPercent);

UCLASS()
class STREETLIFEACCRA_API AStreetLifePlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	AStreetLifePlayerController();

	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;

	// HUD and Menu Toggles
	UFUNCTION(BlueprintCallable, Category = "StreetLife|UI")
	void TogglePauseMenu();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|UI")
	void ToggleWorldMap();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|UI")
	void ToggleInventory();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|UI")
	void ToggleMissions();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|UI")
	void CloseAllModalMenus();

	// Interaction Prompts
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Interaction")
	void ShowInteractionPrompt(const FText& PromptAction, const FString& KeyBinding = TEXT("E"));

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Interaction")
	void ClearInteractionPrompt();

	// Player Stats API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Stats")
	void UpdatePlayerStats(float NewHealth, float NewStamina);

	// Vehicle Driving API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Vehicle")
	void SetDrivingVehicle(bool bDriving, float SpeedKmh = 0.0f, float FuelPercent = 1.0f);

	// Widget Classes configured in Blueprint or Editor
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|UI Classes")
	TSubclassOf<UStreetLifeHUDWidget> HUDWidgetClass;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|UI Classes")
	TSubclassOf<UStreetLifePauseMenuWidget> PauseMenuWidgetClass;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|UI Classes")
	TSubclassOf<UStreetLifeWorldMapWidget> WorldMapWidgetClass;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|UI Classes")
	TSubclassOf<UStreetLifeInventoryWidget> InventoryWidgetClass;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "StreetLife|UI Classes")
	TSubclassOf<UStreetLifeMissionWidget> MissionWidgetClass;

	// Active Widget Instances
	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|UI")
	TObjectPtr<UStreetLifeHUDWidget> ActiveHUDWidget;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|UI")
	TObjectPtr<UStreetLifePauseMenuWidget> ActivePauseMenuWidget;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|UI")
	TObjectPtr<UStreetLifeWorldMapWidget> ActiveWorldMapWidget;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|UI")
	TObjectPtr<UStreetLifeInventoryWidget> ActiveInventoryWidget;

	UPROPERTY(BlueprintReadOnly, Category = "StreetLife|UI")
	TObjectPtr<UStreetLifeMissionWidget> ActiveMissionWidget;

	// Delegates for UI
	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnInteractionPromptChangedSignature OnInteractionPromptChanged;

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnPlayerStatsChangedSignature OnPlayerStatsChanged;

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnVehicleStateChangedSignature OnVehicleStateChanged;

protected:
	float CurrentHealth;
	float CurrentStamina;
	bool bIsDrivingVehicle;
	float VehicleSpeedKmh;
	float VehicleFuel;

	void SetUIMode(bool bEnableUI, UUserWidget* FocusWidget = nullptr);
};
