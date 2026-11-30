#pragma once

#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeSaveGame.h"
#include "Sound/SoundBase.h"
#include "StreetLifeGameInstance.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnMoneyChangedSignature, int32, NewMoneyAmount);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnNotificationTriggeredSignature, const FStreetLifeNotificationData&, Notification);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnMissionUpdatedSignature, const FStreetLifeMissionData&, UpdatedMission);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnDistrictChangedSignature, const FText&, NewDistrict);

UCLASS()
class STREETLIFEACCRA_API UStreetLifeGameInstance : public UGameInstance
{
	GENERATED_BODY()

public:
	UStreetLifeGameInstance();

	virtual void Init() override;

	// Global UI Events
	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnMoneyChangedSignature OnMoneyChanged;

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnNotificationTriggeredSignature OnNotificationTriggered;

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnMissionUpdatedSignature OnMissionUpdated;

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Events")
	FOnDistrictChangedSignature OnDistrictChanged;

	// Money API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Money")
	int32 GetPlayerMoney() const { return CurrentMoneyGHS; }

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Money")
	void AddMoney(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Money")
	bool DeductMoney(int32 Amount);

	// Location API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Location")
	FText GetCurrentDistrict() const { return CurrentDistrictName; }

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Location")
	void SetCurrentDistrict(const FText& InDistrictName);

	// Notification API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Notifications")
	void PostNotification(const FStreetLifeNotificationData& InNotification);

	// Mission API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Missions")
	TArray<FStreetLifeMissionData> GetAllMissions() const { return ActiveMissions; }

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Missions")
	bool GetActiveMission(FStreetLifeMissionData& OutMission) const;

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Missions")
	void SetActiveMission(FName MissionID);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Missions")
	void CompleteMission(FName MissionID);

	// Inventory API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Inventory")
	TArray<FStreetLifeInventoryItem> GetInventory() const { return PlayerInventory; }

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Inventory")
	void AddInventoryItem(const FStreetLifeInventoryItem& Item);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Inventory")
	bool RemoveInventoryItem(FName ItemID, int32 Quantity = 1);

	// Audio API
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Audio")
	void PlayUISound(USoundBase* SoundToPlay);

	// Save / Load System
	UFUNCTION(BlueprintCallable, Category = "StreetLife|SaveLoad")
	bool SaveGameData(const FString& SlotName = TEXT("StreetLifeSave_01"));

	UFUNCTION(BlueprintCallable, Category = "StreetLife|SaveLoad")
	bool LoadGameData(const FString& SlotName = TEXT("StreetLifeSave_01"));

	UFUNCTION(BlueprintCallable, Category = "StreetLife|SaveLoad")
	bool DoesSaveExist(const FString& SlotName = TEXT("StreetLifeSave_01")) const;

	// Settings persistence
	UFUNCTION(BlueprintCallable, Category = "StreetLife|Settings")
	FStreetLifeSavedSettings GetSettings() const { return CachedSettings; }

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Settings")
	void ApplyAndSaveSettings(const FStreetLifeSavedSettings& NewSettings);

	// Character Customization persistence
	UPROPERTY(BlueprintReadWrite, Category = "StreetLife|Customization")
	FStreetLifeCharacterCustomization CharacterAppearance;

protected:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "StreetLife|State")
	int32 CurrentMoneyGHS;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "StreetLife|State")
	FText CurrentDistrictName;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "StreetLife|State")
	TArray<FStreetLifeMissionData> ActiveMissions;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "StreetLife|State")
	FName CurrentActiveMissionID;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "StreetLife|State")
	TArray<FStreetLifeInventoryItem> PlayerInventory;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "StreetLife|Settings")
	FStreetLifeSavedSettings CachedSettings;

	void InitializeMockWorldData();
};
