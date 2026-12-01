#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "StreetLifeUITypes.generated.h"

class UTexture2D;

// ==========================================
// NOTIFICATIONS
// ==========================================
UENUM(BlueprintType)
enum class EStreetLifeNotificationType : uint8
{
	MissionStarted       UMETA(DisplayName = "Mission Started"),
	MissionCompleted     UMETA(DisplayName = "Mission Completed"),
	LocationDiscovered   UMETA(DisplayName = "Location Discovered"),
	MoneyReceived        UMETA(DisplayName = "Money Received"),
	ItemCollected        UMETA(DisplayName = "Item Collected"),
	VehicleUnlocked      UMETA(DisplayName = "Vehicle Unlocked"),
	GeneralWarning       UMETA(DisplayName = "Warning / Alert")
};

USTRUCT(BlueprintType)
struct FStreetLifeNotificationData
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Notification")
	EStreetLifeNotificationType Type = EStreetLifeNotificationType::MissionStarted;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Notification")
	FText Title = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Notification")
	FText Message = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Notification")
	int32 AmountGHS = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Notification")
	float DurationSeconds = 4.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Notification")
	TSoftObjectPtr<UTexture2D> Icon = nullptr;
};

// ==========================================
// MISSIONS
// ==========================================
UENUM(BlueprintType)
enum class EStreetLifeMissionType : uint8
{
	MainStory     UMETA(DisplayName = "Main Story"),
	SideJob       UMETA(DisplayName = "Side Hustle"),
	Delivery      UMETA(DisplayName = "Courier & Transport"),
	Faction       UMETA(DisplayName = "Syndicate / Clan")
};

UENUM(BlueprintType)
enum class EStreetLifeMissionState : uint8
{
	Locked        UMETA(DisplayName = "Locked"),
	Available     UMETA(DisplayName = "Available"),
	Active        UMETA(DisplayName = "Active"),
	Completed     UMETA(DisplayName = "Completed"),
	Failed        UMETA(DisplayName = "Failed")
};

USTRUCT(BlueprintType)
struct FStreetLifeMissionObjective
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	FText Description = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	int32 CurrentCount = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	int32 RequiredCount = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	bool bIsCompleted = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	FVector WorldTargetLocation = FVector::ZeroVector;
};

USTRUCT(BlueprintType)
struct FStreetLifeMissionData : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	FName MissionID = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	FText Title = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	FText Subtitle = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	FText Description = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	EStreetLifeMissionType Type = EStreetLifeMissionType::MainStory;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	EStreetLifeMissionState State = EStreetLifeMissionState::Available;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	int32 RewardGHS = 150;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	int32 RewardReputation = 50;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	TArray<FStreetLifeMissionObjective> Objectives;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mission")
	FText DistrictName = FText::FromString(TEXT("Jamestown"));
};

// ==========================================
// INVENTORY
// ==========================================
UENUM(BlueprintType)
enum class EStreetLifeItemCategory : uint8
{
	Personal       UMETA(DisplayName = "Personal"),
	Consumable     UMETA(DisplayName = "Consumables"),
	Tool           UMETA(DisplayName = "Tools & Tech"),
	Document       UMETA(DisplayName = "Important Documents"),
	Miscellaneous  UMETA(DisplayName = "Miscellaneous")
};

USTRUCT(BlueprintType)
struct FStreetLifeInventoryItem : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	FName ItemID = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	FText ItemName = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	EStreetLifeItemCategory Category = EStreetLifeItemCategory::Personal;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	FText Description = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	int32 Quantity = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	int32 MaxStack = 99;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	float WeightKg = 0.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	int32 ValueGHS = 50;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	bool bIsUsable = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory")
	TSoftObjectPtr<UTexture2D> Icon = nullptr;
};

// ==========================================
// WORLD MAP & MARKERS
// ==========================================
UENUM(BlueprintType)
enum class EStreetLifeMarkerType : uint8
{
	Player        UMETA(DisplayName = "Player Position"),
	MainMission   UMETA(DisplayName = "Main Mission"),
	SideMission   UMETA(DisplayName = "Side Hustle"),
	Shop          UMETA(DisplayName = "Shop / Merchant"),
	Safehouse     UMETA(DisplayName = "Safehouse"),
	Vehicle       UMETA(DisplayName = "Vehicle"),
	Landmark      UMETA(DisplayName = "Landmark"),
	Hospital      UMETA(DisplayName = "Hospital"),
	PoliceStation UMETA(DisplayName = "Police Station")
};

USTRUCT(BlueprintType)
struct FStreetLifeMapMarker
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map")
	FName MarkerID = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map")
	FText Title = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map")
	EStreetLifeMarkerType Type = EStreetLifeMarkerType::MainMission;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map")
	FVector WorldLocation = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map")
	FVector2D NormalizedMapCoords = FVector2D(0.5f, 0.5f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map")
	bool bIsDiscovered = true;
};

// ==========================================
// DIALOGUE
// ==========================================
USTRUCT(BlueprintType)
struct FStreetLifeDialogueChoice
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	FName ChoiceID = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	FText ChoiceText = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	FName TargetNodeID = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	bool bIsExit = false;
};

USTRUCT(BlueprintType)
struct FStreetLifeDialogueNode : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	FName NodeID = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	FText SpeakerName = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	FText DialogueText = FText::GetEmpty();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	TSoftObjectPtr<UTexture2D> SpeakerPortrait = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dialogue")
	TArray<FStreetLifeDialogueChoice> Choices;
};

// ==========================================
// CHARACTER CUSTOMIZATION
// ==========================================
USTRUCT(BlueprintType)
struct FStreetLifeCharacterCustomization
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Customization")
	FString CharacterName = TEXT("KWAME MENSAH");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Customization")
	int32 GenderIndex = 0; // 0 = Male, 1 = Female

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Customization")
	int32 SkinToneIndex = 2;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Customization")
	int32 HairStyleIndex = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Customization")
	int32 HairColorIndex = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Customization")
	int32 TopClothingIndex = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Customization")
	int32 BottomClothingIndex = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Customization")
	int32 ShoesIndex = 0;
};
