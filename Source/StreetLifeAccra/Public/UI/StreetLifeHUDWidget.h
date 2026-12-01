#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeHUDWidget.generated.h"

class UTextBlock;
class UProgressBar;
class UImage;
class UWidget;
class UVerticalBox;
class UBorder;

UCLASS()
class STREETLIFEACCRA_API UStreetLifeHUDWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

	// In-Game Time Update
	UFUNCTION(BlueprintCallable, Category = "HUD")
	void SetInGameTime(int32 Hours, int32 Minutes);

	// Money Update
	UFUNCTION(BlueprintCallable, Category = "HUD")
	void UpdateMoneyDisplay(int32 NewAmount);

	// Location / Neighbourhood Update
	UFUNCTION(BlueprintCallable, Category = "HUD")
	void UpdateDistrictDisplay(const FText& DistrictName);

	// Health & Stamina Updates
	UFUNCTION(BlueprintCallable, Category = "HUD")
	void UpdateHealthStamina(float HealthPercent, float StaminaPercent);

	// Vehicle Status Updates
	UFUNCTION(BlueprintCallable, Category = "HUD")
	void UpdateVehicleTelemetry(bool bIsDriving, float SpeedKmh, float FuelPercent);

	// Cockpit Glass Telemetry Updates (Mode pill, P/R/N/D gear, Odometer, Navigation target)
	UFUNCTION(BlueprintCallable, Category = "HUD|Cockpit")
	void UpdateCockpitTelemetry(const FText& DriveModeLabel, const FString& GearCode, float OdometerKm, const FText& NavDestination, float NavDistanceKm);

	// Mission Tracker Updates
	UFUNCTION(BlueprintCallable, Category = "HUD")
	void UpdateActiveMission(const FStreetLifeMissionData& MissionData);

	UFUNCTION(BlueprintCallable, Category = "HUD")
	void UpdateWaypointDistance(float DistanceMeters);

	// Contextual Interaction Prompts
	UFUNCTION(BlueprintCallable, Category = "HUD")
	void SetInteractionPrompt(const FText& PromptText);

	UFUNCTION(BlueprintCallable, Category = "HUD")
	void HideInteractionPrompt();

	// Minimap Radar Rotation & Blip updates
	UFUNCTION(BlueprintCallable, Category = "HUD|Minimap")
	void UpdateMinimapOrientation(float PlayerYawAngle, const FVector2D& PlayerWorldLocation);

	// Quick-Access Hotbar & Diagnostics Readout
	UFUNCTION(BlueprintCallable, Category = "HUD|Hotbar")
	void SelectHotbarSlot(int32 SlotIndex);

	UFUNCTION(BlueprintCallable, Category = "HUD|Diagnostics")
	void UpdateFPSDisplay(int32 CurrentFPS);

protected:
	// Top Right Widgets
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_Time;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_Money;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_LocationDistrict;

	// Bottom Left Minimap
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UWidget> MinimapContainer;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UImage> Img_MinimapRadar;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UImage> Img_PlayerBlip;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UImage> Img_WaypointBlip;

	// Bottom Right Status & Telemetry
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UProgressBar> Bar_Health;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UProgressBar> Bar_Stamina;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UWidget> VehicleTelemetryContainer;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_VehicleSpeed;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UProgressBar> Bar_VehicleFuel;

	// Sleek Obsidian Cockpit Optional Bindings
	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_DriveMode;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_GearIndicator;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_Odometer;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_NavDestination;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_NavDistance;

	// Quick-Access 6-Slot Hotbar & Center Reticle / FPS
	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UWidget> HotbarContainer;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UBorder> HotbarSlot_1;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UBorder> HotbarSlot_2;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UBorder> HotbarSlot_3;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UBorder> HotbarSlot_4;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UBorder> HotbarSlot_5;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UBorder> HotbarSlot_6;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_FPS;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UImage> Img_Crosshair;

	// Mission Objective Area
	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UWidget> MissionTrackerContainer;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_MissionTitle;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_MissionObjective;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_WaypointDistance;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_MissionProgress;

	// Contextual Interaction Prompt Area
	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UWidget> InteractionPromptContainer;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_InteractionAction;

	// Low health alert trigger
	UFUNCTION(BlueprintImplementableEvent, Category = "HUD|FX")
	void OnLowHealthWarning(bool bIsCritical);

	UFUNCTION(BlueprintImplementableEvent, Category = "HUD|Animation")
	void PlayMoneyUpdateAnim();

	UFUNCTION(BlueprintImplementableEvent, Category = "HUD|Animation")
	void PlayInteractionPromptAnim(bool bVisible);

private:
	int32 CachedHours;
	int32 CachedMinutes;
	float TimeAccumulator;

	// Smooth interpolated UI state (active only while values converge)
	float TargetHealthPct;
	float DisplayedHealthPct;
	float TargetStaminaPct;
	float DisplayedStaminaPct;
	float TargetMoneyValue;
	float DisplayedMoneyValue;
	bool bVitalsAnimating;
	bool bMoneyAnimating;
	FVector ActiveMissionWorldLocation;
};
