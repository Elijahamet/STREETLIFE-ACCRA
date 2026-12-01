#include "StreetLifeGameInstance.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/GameUserSettings.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

UStreetLifeGameInstance::UStreetLifeGameInstance()
{
	CurrentMoneyGHS = 420;
	CurrentDistrictName = FText::FromString(TEXT("OSU · OXFORD STREET"));
	CurrentActiveMissionID = TEXT("MIS_FirstDelivery");
}

void UStreetLifeGameInstance::Init()
{
	Super::Init();
	InitializeMockWorldData();
}

void UStreetLifeGameInstance::InitializeMockWorldData()
{
	// 1. Initial Missions
	FStreetLifeMissionData FirstDelivery;
	FirstDelivery.MissionID = TEXT("MIS_FirstDelivery");
	FirstDelivery.Title = FText::FromString(TEXT("FIRST DELIVERY"));
	FirstDelivery.Subtitle = FText::FromString(TEXT("Main Mission · Chapter 1"));
	FirstDelivery.Description = FText::FromString(TEXT("Auntie Efua needs a package at a customer's place across Osu before dark. Fast, honest couriers earn trust in this city, and trust opens doors."));
	FirstDelivery.Type = EStreetLifeMissionType::MainStory;
	FirstDelivery.State = EStreetLifeMissionState::Active;
	FirstDelivery.RewardGHS = 150;
	FirstDelivery.RewardReputation = 50;
	FirstDelivery.DistrictName = FText::FromString(TEXT("Osu"));

	FStreetLifeMissionObjective Obj1;
	Obj1.Description = FText::FromString(TEXT("Collect the package from Auntie Efua's shop"));
	Obj1.CurrentCount = 0;
	Obj1.RequiredCount = 1;
	Obj1.bIsCompleted = false;
	Obj1.WorldTargetLocation = FVector(12000.0f, -4500.0f, 150.0f);

	FStreetLifeMissionObjective Obj2;
	Obj2.Description = FText::FromString(TEXT("Travel to the delivery address in Osu"));
	Obj2.CurrentCount = 0;
	Obj2.RequiredCount = 1;
	Obj2.bIsCompleted = false;
	Obj2.WorldTargetLocation = FVector(-8500.0f, 14200.0f, 210.0f);

	FStreetLifeMissionObjective Obj3;
	Obj3.Description = FText::FromString(TEXT("Hand over the package to the customer"));
	Obj3.CurrentCount = 0;
	Obj3.RequiredCount = 1;
	Obj3.bIsCompleted = false;
	Obj3.WorldTargetLocation = FVector(-8500.0f, 14200.0f, 210.0f);

	FirstDelivery.Objectives.Add(Obj1);
	FirstDelivery.Objectives.Add(Obj2);
	FirstDelivery.Objectives.Add(Obj3);
	ActiveMissions.Add(FirstDelivery);

	// Side / Available Mission
	FStreetLifeMissionData RightConnection;
	RightConnection.MissionID = TEXT("MIS_RightConnection");
	RightConnection.Title = FText::FromString(TEXT("THE RIGHT CONNECTION"));
	RightConnection.Subtitle = FText::FromString(TEXT("Jamestown · Requires Level 2"));
	RightConnection.Description = FText::FromString(TEXT("Meet Uncle Kwesi's associate at Jamestown Harbor to expand your courier network."));
	RightConnection.Type = EStreetLifeMissionType::SideJob;
	RightConnection.State = EStreetLifeMissionState::Available;
	RightConnection.RewardGHS = 300;
	RightConnection.RewardReputation = 75;
	RightConnection.DistrictName = FText::FromString(TEXT("Jamestown"));

	FStreetLifeMissionObjective SideObj;
	SideObj.Description = FText::FromString(TEXT("Meet contact at Jamestown Lighthouse"));
	SideObj.CurrentCount = 0;
	SideObj.RequiredCount = 1;
	SideObj.bIsCompleted = false;
	SideObj.WorldTargetLocation = FVector(2000.0f, 6000.0f, 100.0f);
	RightConnection.Objectives.Add(SideObj);
	ActiveMissions.Add(RightConnection);

	// 2. Initial Inventory Items
	FStreetLifeInventoryItem GhanaCard;
	GhanaCard.ItemID = TEXT("ITEM_GhanaCard");
	GhanaCard.ItemName = FText::FromString(TEXT("Ghana Card"));
	GhanaCard.Category = EStreetLifeItemCategory::Personal;
	GhanaCard.Description = FText::FromString(TEXT("National identification document. Essential for safe passage at city checkpoints."));
	GhanaCard.Quantity = 1;
	GhanaCard.WeightKg = 0.05f;
	GhanaCard.ValueGHS = 0;
	GhanaCard.bIsUsable = false;
	PlayerInventory.Add(GhanaCard);

	FStreetLifeInventoryItem SmartPhone;
	SmartPhone.ItemID = TEXT("ITEM_SmartPhone");
	SmartPhone.ItemName = FText::FromString(TEXT("AccraTech Smartphone"));
	SmartPhone.Category = EStreetLifeItemCategory::Tool;
	SmartPhone.Description = FText::FromString(TEXT("Prepaid smartphone loaded with mobile money apps, contacts, and GPS maps."));
	SmartPhone.Quantity = 1;
	SmartPhone.WeightKg = 0.2f;
	SmartPhone.ValueGHS = 400;
	SmartPhone.bIsUsable = true;
	PlayerInventory.Add(SmartPhone);

	FStreetLifeInventoryItem WaterSachet;
	WaterSachet.ItemID = TEXT("ITEM_PureWater");
	WaterSachet.ItemName = FText::FromString(TEXT("Chilled Pure Water Sachet"));
	WaterSachet.Category = EStreetLifeItemCategory::Consumable;
	WaterSachet.Description = FText::FromString(TEXT("Quenches heat exhaustion. Restores 35% stamina immediately."));
	WaterSachet.Quantity = 4;
	WaterSachet.WeightKg = 0.5f;
	WaterSachet.ValueGHS = 2;
	WaterSachet.bIsUsable = true;
	PlayerInventory.Add(WaterSachet);

	FStreetLifeInventoryItem DeliveryPackage;
	DeliveryPackage.ItemID = TEXT("ITEM_DeliveryPackage");
	DeliveryPackage.ItemName = FText::FromString(TEXT("Sealed Delivery Parcel"));
	DeliveryPackage.Category = EStreetLifeItemCategory::Document;
	DeliveryPackage.Description = FText::FromString(TEXT("Fragile package marked for delivery to Oxford Street. Do not open."));
	DeliveryPackage.Quantity = 1;
	DeliveryPackage.WeightKg = 1.2f;
	DeliveryPackage.ValueGHS = 150;
	DeliveryPackage.bIsUsable = false;
	PlayerInventory.Add(DeliveryPackage);
}

void UStreetLifeGameInstance::AddMoney(int32 Amount)
{
	if (Amount <= 0) return;
	CurrentMoneyGHS += Amount;
	OnMoneyChanged.Broadcast(CurrentMoneyGHS);

	FStreetLifeNotificationData Note;
	Note.Type = EStreetLifeNotificationType::MoneyReceived;
	Note.Title = FText::FromString(TEXT("MONEY RECEIVED"));
	Note.Message = FText::Format(FText::FromString(TEXT("+GH₵ {0} added to your wallet")), FText::AsNumber(Amount));
	Note.AmountGHS = Amount;
	Note.DurationSeconds = 3.5f;
	PostNotification(Note);
}

bool UStreetLifeGameInstance::DeductMoney(int32 Amount)
{
	if (Amount <= 0 || CurrentMoneyGHS < Amount)
	{
		return false;
	}
	CurrentMoneyGHS -= Amount;
	OnMoneyChanged.Broadcast(CurrentMoneyGHS);
	return true;
}

void UStreetLifeGameInstance::SetCurrentDistrict(const FText& InDistrictName)
{
	if (!CurrentDistrictName.EqualTo(InDistrictName))
	{
		CurrentDistrictName = InDistrictName;
		OnDistrictChanged.Broadcast(CurrentDistrictName);

		FStreetLifeNotificationData Note;
		Note.Type = EStreetLifeNotificationType::LocationDiscovered;
		Note.Title = FText::FromString(TEXT("DISTRICT ENTERED"));
		Note.Message = InDistrictName;
		Note.DurationSeconds = 4.0f;
		PostNotification(Note);
	}
}

void UStreetLifeGameInstance::PostNotification(const FStreetLifeNotificationData& InNotification)
{
	OnNotificationTriggered.Broadcast(InNotification);
}

bool UStreetLifeGameInstance::GetActiveMission(FStreetLifeMissionData& OutMission) const
{
	for (const FStreetLifeMissionData& Mission : ActiveMissions)
	{
		if (Mission.MissionID == CurrentActiveMissionID && Mission.State == EStreetLifeMissionState::Active)
		{
			OutMission = Mission;
			return true;
		}
	}
	if (ActiveMissions.Num() > 0)
	{
		OutMission = ActiveMissions[0];
		return true;
	}
	return false;
}

void UStreetLifeGameInstance::SetActiveMission(FName MissionID)
{
	CurrentActiveMissionID = MissionID;
	for (FStreetLifeMissionData& Mission : ActiveMissions)
	{
		if (Mission.MissionID == MissionID)
		{
			Mission.State = EStreetLifeMissionState::Active;
			OnMissionUpdated.Broadcast(Mission);

			FStreetLifeNotificationData Note;
			Note.Type = EStreetLifeNotificationType::MissionStarted;
			Note.Title = FText::FromString(TEXT("MISSION TRACKED"));
			Note.Message = Mission.Title;
			PostNotification(Note);
			break;
		}
	}
}

void UStreetLifeGameInstance::CompleteMission(FName MissionID)
{
	for (FStreetLifeMissionData& Mission : ActiveMissions)
	{
		if (Mission.MissionID == MissionID)
		{
			Mission.State = EStreetLifeMissionState::Completed;
			AddMoney(Mission.RewardGHS);

			FStreetLifeNotificationData Note;
			Note.Type = EStreetLifeNotificationType::MissionCompleted;
			Note.Title = FText::FromString(TEXT("MISSION COMPLETED"));
			Note.Message = FText::Format(FText::FromString(TEXT("{0} completed! Reward: GH₵ {1}")), Mission.Title, FText::AsNumber(Mission.RewardGHS));
			Note.AmountGHS = Mission.RewardGHS;
			PostNotification(Note);

			OnMissionUpdated.Broadcast(Mission);
			break;
		}
	}
}

void UStreetLifeGameInstance::AddInventoryItem(const FStreetLifeInventoryItem& Item)
{
	for (FStreetLifeInventoryItem& Existing : PlayerInventory)
	{
		if (Existing.ItemID == Item.ItemID)
		{
			Existing.Quantity += Item.Quantity;
			return;
		}
	}
	PlayerInventory.Add(Item);

	FStreetLifeNotificationData Note;
	Note.Type = EStreetLifeNotificationType::ItemCollected;
	Note.Title = FText::FromString(TEXT("ITEM ACQUIRED"));
	Note.Message = Item.ItemName;
	PostNotification(Note);
}

bool UStreetLifeGameInstance::RemoveInventoryItem(FName ItemID, int32 Quantity)
{
	for (int32 i = 0; i < PlayerInventory.Num(); ++i)
	{
		if (PlayerInventory[i].ItemID == ItemID)
		{
			if (PlayerInventory[i].Quantity > Quantity)
			{
				PlayerInventory[i].Quantity -= Quantity;
				return true;
			}
			else
			{
				PlayerInventory.RemoveAt(i);
				return true;
			}
		}
	}
	return false;
}

void UStreetLifeGameInstance::PlayUISound(USoundBase* SoundToPlay)
{
	if (SoundToPlay && GetWorld())
	{
		UGameplayStatics::PlaySound2D(GetWorld(), SoundToPlay);
	}
}

bool UStreetLifeGameInstance::SaveGameData(const FString& SlotName)
{
	UStreetLifeSaveGame* SaveObj = Cast<UStreetLifeSaveGame>(UGameplayStatics::CreateSaveGameObject(UStreetLifeSaveGame::StaticClass()));
	if (!SaveObj) return false;

	SaveObj->SlotName = SlotName;
	SaveObj->SaveTimestamp = FDateTime::Now();
	SaveObj->PlayerName = FText::FromString(CharacterAppearance.CharacterName);
	SaveObj->MoneyGHS = CurrentMoneyGHS;
	SaveObj->CurrentDistrict = CurrentDistrictName;
	SaveObj->CharacterAppearance = CharacterAppearance;
	SaveObj->InventoryItems = PlayerInventory;
	SaveObj->Missions = ActiveMissions;
	SaveObj->ActiveMissionID = CurrentActiveMissionID;
	SaveObj->SavedSettings = CachedSettings;

	return UGameplayStatics::SaveGameToSlot(SaveObj, SlotName, 0);
}

bool UStreetLifeGameInstance::LoadGameData(const FString& SlotName)
{
	if (!UGameplayStatics::DoesSaveGameExist(SlotName, 0))
	{
		return false;
	}

	UStreetLifeSaveGame* LoadedObj = Cast<UStreetLifeSaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName, 0));
	if (!LoadedObj) return false;

	CurrentMoneyGHS = LoadedObj->MoneyGHS;
	CurrentDistrictName = LoadedObj->CurrentDistrict;
	CharacterAppearance = LoadedObj->CharacterAppearance;
	PlayerInventory = LoadedObj->InventoryItems;
	ActiveMissions = LoadedObj->Missions;
	CurrentActiveMissionID = LoadedObj->ActiveMissionID;
	CachedSettings = LoadedObj->SavedSettings;

	OnMoneyChanged.Broadcast(CurrentMoneyGHS);
	OnDistrictChanged.Broadcast(CurrentDistrictName);

	FStreetLifeMissionData ActiveMission;
	if (GetActiveMission(ActiveMission))
	{
		OnMissionUpdated.Broadcast(ActiveMission);
	}

	return true;
}

bool UStreetLifeGameInstance::DoesSaveExist(const FString& SlotName) const
{
	return UGameplayStatics::DoesSaveGameExist(SlotName, 0);
}

void UStreetLifeGameInstance::ApplyAndSaveSettings(const FStreetLifeSavedSettings& NewSettings)
{
	CachedSettings = NewSettings;

	UGameUserSettings* UserSettings = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (UserSettings)
	{
		UserSettings->SetScreenResolution(FIntPoint(NewSettings.ResolutionWidth, NewSettings.ResolutionHeight));
		EWindowMode::Type Mode = EWindowMode::WindowedFullscreen;
		if (NewSettings.WindowMode == 0) Mode = EWindowMode::Fullscreen;
		else if (NewSettings.WindowMode == 2) Mode = EWindowMode::Windowed;
		UserSettings->SetFullscreenMode(Mode);
		UserSettings->SetVSyncEnabled(NewSettings.bVSync);
		UserSettings->SetOverallScalabilityLevel(NewSettings.OverallQuality);
		UserSettings->ApplySettings(false);
	}

	SaveGameData(TEXT("StreetLife_Settings"));
}
