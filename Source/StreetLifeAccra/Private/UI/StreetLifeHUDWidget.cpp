#include "UI/StreetLifeHUDWidget.h"
#include "Components/TextBlock.h"
#include "Components/ProgressBar.h"
#include "Components/Image.h"
#include "Components/Border.h"
#include "GameFramework/Pawn.h"
#include "StreetLifeGameInstance.h"
#include "StreetLifePlayerController.h"

void UStreetLifeHUDWidget::NativeConstruct()
{
	Super::NativeConstruct();

	CachedHours = 14;
	CachedMinutes = 20;
	TimeAccumulator = 0.0f;
	TargetHealthPct = 1.0f;
	DisplayedHealthPct = 1.0f;
	TargetStaminaPct = 1.0f;
	DisplayedStaminaPct = 1.0f;
	TargetMoneyValue = 420.0f;
	DisplayedMoneyValue = 420.0f;
	bVitalsAnimating = false;
	bMoneyAnimating = false;
	ActiveMissionWorldLocation = FVector::ZeroVector;
	SetInGameTime(CachedHours, CachedMinutes);

	// Connect to GameInstance
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		UpdateMoneyDisplay(GI->GetPlayerMoney());
		UpdateDistrictDisplay(GI->GetCurrentDistrict());

		GI->OnMoneyChanged.AddDynamic(this, &UStreetLifeHUDWidget::UpdateMoneyDisplay);
		GI->OnDistrictChanged.AddDynamic(this, &UStreetLifeHUDWidget::UpdateDistrictDisplay);
		GI->OnMissionUpdated.AddDynamic(this, &UStreetLifeHUDWidget::UpdateActiveMission);

		FStreetLifeMissionData ActiveMission;
		if (GI->GetActiveMission(ActiveMission))
		{
			UpdateActiveMission(ActiveMission);
		}
	}

	// Connect to PlayerController
	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
	if (PC)
	{
		PC->OnInteractionPromptChanged.AddDynamic(this, &UStreetLifeHUDWidget::SetInteractionPrompt);
		PC->OnPlayerStatsChanged.AddDynamic(this, &UStreetLifeHUDWidget::UpdateHealthStamina);
		PC->OnVehicleStateChanged.AddDynamic(this, &UStreetLifeHUDWidget::UpdateVehicleTelemetry);
	}

	// Default state
	UpdateHealthStamina(1.0f, 1.0f);
	UpdateVehicleTelemetry(false, 0.0f, 0.85f);
	UpdateCockpitTelemetry(FText::FromString(TEXT("NORMAL")), TEXT("D"), 13638.0f, FText::FromString(TEXT("OSU / OXFORD ST")), 2.4f);
	HideInteractionPrompt();
}

void UStreetLifeHUDWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	// Smooth Health & Stamina bar interpolation (no work when converged)
	if (bVitalsAnimating)
	{
		DisplayedHealthPct = FMath::FInterpTo(DisplayedHealthPct, TargetHealthPct, InDeltaTime, 8.0f);
		DisplayedStaminaPct = FMath::FInterpTo(DisplayedStaminaPct, TargetStaminaPct, InDeltaTime, 10.0f);

		if (Bar_Health)
		{
			Bar_Health->SetPercent(DisplayedHealthPct);
		}
		if (Bar_Stamina)
		{
			Bar_Stamina->SetPercent(DisplayedStaminaPct);
		}

		if (FMath::Abs(DisplayedHealthPct - TargetHealthPct) < 0.002f && FMath::Abs(DisplayedStaminaPct - TargetStaminaPct) < 0.002f)
		{
			DisplayedHealthPct = TargetHealthPct;
			DisplayedStaminaPct = TargetStaminaPct;
			if (Bar_Health) Bar_Health->SetPercent(DisplayedHealthPct);
			if (Bar_Stamina) Bar_Stamina->SetPercent(DisplayedStaminaPct);
			bVitalsAnimating = false;
		}
	}

	// Smooth rolling Money counter interpolation
	if (bMoneyAnimating && Text_Money)
	{
		DisplayedMoneyValue = FMath::FInterpTo(DisplayedMoneyValue, TargetMoneyValue, InDeltaTime, 9.0f);
		const int32 RoundedMoney = FMath::RoundToInt(DisplayedMoneyValue);
		FString MoneyStr = FString::Printf(TEXT("GHS %s"), *FText::AsNumber(RoundedMoney).ToString());
		Text_Money->SetText(FText::FromString(MoneyStr));

		if (FMath::Abs(DisplayedMoneyValue - TargetMoneyValue) < 0.5f)
		{
			DisplayedMoneyValue = TargetMoneyValue;
			bMoneyAnimating = false;
			FString FinalStr = FString::Printf(TEXT("GHS %s"), *FText::AsNumber(FMath::RoundToInt(TargetMoneyValue)).ToString());
			Text_Money->SetText(FText::FromString(FinalStr));
		}
	}

	// In-game time progression (1 real second = 20 in-game seconds)
	TimeAccumulator += InDeltaTime;
	if (TimeAccumulator >= 3.0f)
	{
		TimeAccumulator = 0.0f;
		CachedMinutes++;
		if (CachedMinutes >= 60)
		{
			CachedMinutes = 0;
			CachedHours = (CachedHours + 1) % 24;
		}
		SetInGameTime(CachedHours, CachedMinutes);
	}

	// Update Minimap rotation from Player Pawn Yaw
	APawn* OwningPawn = GetOwningPlayerPawn();
	if (OwningPawn)
	{
		const float Yaw = OwningPawn->GetActorRotation().Yaw;
		UpdateMinimapOrientation(Yaw, FVector2D(OwningPawn->GetActorLocation().X, OwningPawn->GetActorLocation().Y));
	}
}

void UStreetLifeHUDWidget::SetInGameTime(int32 Hours, int32 Minutes)
{
	if (Text_Time)
	{
		FString FormattedTime = FString::Printf(TEXT("%02d:%02d"), Hours, Minutes);
		Text_Time->SetText(FText::FromString(FormattedTime));
	}
}

void UStreetLifeHUDWidget::UpdateMoneyDisplay(int32 NewAmount)
{
	TargetMoneyValue = (float)NewAmount;
	bMoneyAnimating = true;
	PlayMoneyUpdateAnim();
}

void UStreetLifeHUDWidget::UpdateDistrictDisplay(const FText& DistrictName)
{
	if (Text_LocationDistrict)
	{
		Text_LocationDistrict->SetText(DistrictName);
	}
}

void UStreetLifeHUDWidget::UpdateHealthStamina(float HealthPercent, float StaminaPercent)
{
	TargetHealthPct = FMath::Clamp(HealthPercent, 0.0f, 1.0f);
	TargetStaminaPct = FMath::Clamp(StaminaPercent, 0.0f, 1.0f);
	bVitalsAnimating = true;

	if (TargetHealthPct < 0.25f)
	{
		OnLowHealthWarning(true);
	}
	else
	{
		OnLowHealthWarning(false);
	}
}

void UStreetLifeHUDWidget::UpdateVehicleTelemetry(bool bIsDriving, float SpeedKmh, float FuelPercent)
{
	if (VehicleTelemetryContainer)
	{
		VehicleTelemetryContainer->SetVisibility(bIsDriving ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
	}

	if (Text_VehicleSpeed && bIsDriving)
	{
		FString SpeedStr = FString::Printf(TEXT("%d KM/H"), FMath::RoundToInt(SpeedKmh));
		Text_VehicleSpeed->SetText(FText::FromString(SpeedStr));
	}

	if (Bar_VehicleFuel && bIsDriving)
	{
		Bar_VehicleFuel->SetPercent(FMath::Clamp(FuelPercent, 0.0f, 1.0f));
	}
}

void UStreetLifeHUDWidget::UpdateCockpitTelemetry(const FText& DriveModeLabel, const FString& GearCode, float OdometerKm, const FText& NavDestination, float NavDistanceKm)
{
	if (Text_DriveMode)
	{
		Text_DriveMode->SetText(DriveModeLabel);
	}
	if (Text_GearIndicator)
	{
		Text_GearIndicator->SetText(FText::FromString(GearCode));
	}
	if (Text_Odometer)
	{
		FString OdoStr = FString::Printf(TEXT("ODO %d KM"), FMath::RoundToInt(OdometerKm));
		Text_Odometer->SetText(FText::FromString(OdoStr));
	}
	if (Text_NavDestination)
	{
		Text_NavDestination->SetText(NavDestination);
	}
	if (Text_NavDistance)
	{
		FString DistStr = FString::Printf(TEXT("%.1f km"), NavDistanceKm);
		Text_NavDistance->SetText(FText::FromString(DistStr));
	}
}

void UStreetLifeHUDWidget::UpdateActiveMission(const FStreetLifeMissionData& MissionData)
{
	if (MissionTrackerContainer)
	{
		MissionTrackerContainer->SetVisibility(ESlateVisibility::Visible);
	}

	if (MissionData.Objectives.Num() > 0)
	{
		ActiveMissionWorldLocation = MissionData.Objectives[0].WorldTargetLocation;
	}

	if (Text_MissionTitle)
	{
		Text_MissionTitle->SetText(MissionData.Title);
	}

	if (MissionData.Objectives.Num() > 0)
	{
		int32 CompletedCount = 0;
		FText CurrentObjText = FText::GetEmpty();

		for (const FStreetLifeMissionObjective& Obj : MissionData.Objectives)
		{
			if (Obj.bIsCompleted)
			{
				CompletedCount++;
			}
			else if (CurrentObjText.IsEmpty())
			{
				CurrentObjText = Obj.Description;
			}
		}

		if (Text_MissionObjective)
		{
			Text_MissionObjective->SetText(CurrentObjText.IsEmpty() ? MissionData.Objectives.Last().Description : CurrentObjText);
		}

		if (Text_MissionProgress)
		{
			FString Prog = FString::Printf(TEXT("%d/%d"), CompletedCount, MissionData.Objectives.Num());
			Text_MissionProgress->SetText(FText::FromString(Prog));
		}
	}
}

void UStreetLifeHUDWidget::UpdateWaypointDistance(float DistanceMeters)
{
	if (Text_WaypointDistance)
	{
		FString DistStr = FString::Printf(TEXT("%.0fm"), DistanceMeters);
		Text_WaypointDistance->SetText(FText::FromString(DistStr));
	}
}

void UStreetLifeHUDWidget::SetInteractionPrompt(const FText& PromptText)
{
	if (PromptText.IsEmpty())
	{
		HideInteractionPrompt();
		return;
	}

	if (InteractionPromptContainer)
	{
		InteractionPromptContainer->SetVisibility(ESlateVisibility::Visible);
		PlayInteractionPromptAnim(true);
	}

	if (Text_InteractionAction)
	{
		Text_InteractionAction->SetText(PromptText);
	}
}

void UStreetLifeHUDWidget::HideInteractionPrompt()
{
	if (InteractionPromptContainer)
	{
		PlayInteractionPromptAnim(false);
		InteractionPromptContainer->SetVisibility(ESlateVisibility::Collapsed);
	}
}

void UStreetLifeHUDWidget::UpdateMinimapOrientation(float PlayerYawAngle, const FVector2D& PlayerWorldLocation)
{
	if (Img_PlayerBlip)
	{
		Img_PlayerBlip->SetRenderTransformAngle(PlayerYawAngle);
	}

	// Update waypoint distance & minimap relative blip offset if mission target exists
	if (!ActiveMissionWorldLocation.IsZero())
	{
		const FVector2D Target2D(ActiveMissionWorldLocation.X, ActiveMissionWorldLocation.Y);
		const float DistUnits = (Target2D - PlayerWorldLocation).Size();
		UpdateWaypointDistance(DistUnits * 0.01f); // 100 UE units = 1 meter
	}
}

void UStreetLifeHUDWidget::SelectHotbarSlot(int32 SlotIndex)
{
	UBorder* Slots[6] = {
		HotbarSlot_1,
		HotbarSlot_2,
		HotbarSlot_3,
		HotbarSlot_4,
		HotbarSlot_5,
		HotbarSlot_6
	};

	const FLinearColor ActiveColor(0.898f, 0.663f, 0.235f, 0.95f);   // Warm Gold #E5A93C
	const FLinearColor InactiveColor(0.071f, 0.078f, 0.094f, 0.85f); // Deep Charcoal #121418

	for (int32 i = 0; i < 6; ++i)
	{
		if (Slots[i])
		{
			Slots[i]->SetBrushColor((i == SlotIndex) ? ActiveColor : InactiveColor);
		}
	}
}

void UStreetLifeHUDWidget::UpdateFPSDisplay(int32 CurrentFPS)
{
	if (Text_FPS)
	{
		FString FPSStr = FString::Printf(TEXT("FPS :%d"), FMath::Clamp(CurrentFPS, 0, 999));
		Text_FPS->SetText(FText::FromString(FPSStr));
	}
}
