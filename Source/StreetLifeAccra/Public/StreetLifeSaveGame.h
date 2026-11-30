#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeSaveGame.generated.h"

USTRUCT(BlueprintType)
struct FStreetLifeSavedSettings
{
	GENERATED_BODY()

	// Audio
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	float MasterVolume = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	float MusicVolume = 0.8f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	float SFXVolume = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	float DialogueVolume = 1.0f;

	// Graphics / Display
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	int32 ResolutionWidth = 1920;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	int32 ResolutionHeight = 1080;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	int32 WindowMode = 1; // 0=Fullscreen, 1=Borderless, 2=Windowed

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	bool bVSync = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	int32 OverallQuality = 2; // 0=Low, 1=Medium, 2=High, 3=Epic

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	float Brightness = 1.0f;

	// Gameplay / Controls
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	bool bSubtitlesEnabled = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	float MouseSensitivity = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Settings")
	bool bInvertYAxis = false;
};

UCLASS()
class STREETLIFEACCRA_API UStreetLifeSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	UStreetLifeSaveGame();

	UPROPERTY(VisibleAnywhere, Category = "SaveMeta")
	FString SlotName;

	UPROPERTY(VisibleAnywhere, Category = "SaveMeta")
	uint32 UserIndex;

	UPROPERTY(VisibleAnywhere, Category = "SaveMeta")
	FDateTime SaveTimestamp;

	UPROPERTY(VisibleAnywhere, Category = "SaveMeta")
	float TotalPlayTimeSeconds;

	// Player State
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "PlayerState")
	FText PlayerName;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "PlayerState")
	int32 MoneyGHS;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "PlayerState")
	FText CurrentDistrict;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "PlayerState")
	FStreetLifeCharacterCustomization CharacterAppearance;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Inventory")
	TArray<FStreetLifeInventoryItem> InventoryItems;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Missions")
	TArray<FStreetLifeMissionData> Missions;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Missions")
	FName ActiveMissionID;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Settings")
	FStreetLifeSavedSettings SavedSettings;
};
