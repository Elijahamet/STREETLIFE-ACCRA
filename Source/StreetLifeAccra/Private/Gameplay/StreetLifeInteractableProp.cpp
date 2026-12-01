#include "Gameplay/StreetLifeInteractableProp.h"
#include "Components/StaticMeshComponent.h"
#include "StreetLifeGameInstance.h"
#include "StreetLifePlayerController.h"
#include "Gameplay/StreetLifeCharacter.h"
#include "StreetLifeUITypes.h"

AStreetLifeInteractableProp::AStreetLifeInteractableProp()
{
	PrimaryActorTick.bCanEverTick = false;

	PropMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PropMesh"));
	if (PropMesh)
	{
		RootComponent = PropMesh;
	}

	PropKind = EStreetLifePropKind::CollectibleParcel;
	PromptText = FText::FromString(TEXT("COLLECT SEALED PACKAGE"));
	KeyLabel = TEXT("E");
	bHasBeenUsed = false;
	bDoorIsOpen = false;
}

void AStreetLifeInteractableProp::ConfigureProp(EStreetLifePropKind InKind, const FText& InPromptText, const FVector& InMeshScale)
{
	PropKind = InKind;
	PromptText = InPromptText;
	if (PropMesh)
	{
		PropMesh->SetWorldScale3D(InMeshScale);
	}
}

FText AStreetLifeInteractableProp::GetInteractionPromptText_Implementation() const
{
	return PromptText;
}

FString AStreetLifeInteractableProp::GetInteractionKeyLabel_Implementation() const
{
	return KeyLabel;
}

bool AStreetLifeInteractableProp::CanInteract_Implementation(AActor* Interactor) const
{
	if (!Interactor)
	{
		return false;
	}
	if (PropKind == EStreetLifePropKind::CollectibleParcel && bHasBeenUsed)
	{
		return false;
	}
	return true;
}

void AStreetLifeInteractableProp::OnInteract_Implementation(AActor* Interactor, AStreetLifePlayerController* PlayerController)
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());

	switch (PropKind)
	{
	case EStreetLifePropKind::CollectibleParcel:
		if (!bHasBeenUsed)
		{
			bHasBeenUsed = true;
			SetActorHiddenInGame(true);
			SetActorEnableCollision(false);

			if (GI)
			{
				FStreetLifeInventoryItem Parcel;
				Parcel.ItemID = TEXT("ITEM_DeliveryPackage");
				Parcel.ItemName = FText::FromString(TEXT("Sealed Package"));
				Parcel.Category = EStreetLifeItemCategory::Document;
				Parcel.Description = FText::FromString(TEXT("Parcel collected from Auntie Efua's provisions kiosk in Osu."));
				Parcel.Quantity = 1;
				Parcel.WeightKg = 0.8f;
				Parcel.ValueGHS = 150;
				Parcel.bIsUsable = false;
				GI->AddInventoryItem(Parcel);

				FStreetLifeNotificationData Note;
				Note.Type = EStreetLifeNotificationType::ItemCollected;
				Note.Title = FText::FromString(TEXT("SEALED PACKAGE × 1"));
				Note.Message = FText::FromString(TEXT("Deliver intact to the Osu customer."));
				Note.DurationSeconds = 4.0f;
				GI->PostNotification(Note);
			}
			if (PlayerController)
			{
				PlayerController->ClearInteractionPrompt();
			}
		}
		break;

	case EStreetLifePropKind::NPCStallkeeper:
		if (GI)
		{
			FStreetLifeNotificationData Note;
			Note.Type = EStreetLifeNotificationType::MissionStarted;
			Note.Title = FText::FromString(TEXT("AUNTIE EFUA · PROVISIONS"));
			Note.Message = FText::FromString(TEXT("Take the parcel across Oxford Street before dark for GHS 150."));
			Note.DurationSeconds = 4.5f;
			GI->PostNotification(Note);
		}
		break;

	case EStreetLifePropKind::ShopDoor:
		bDoorIsOpen = !bDoorIsOpen;
		AddActorLocalRotation(FRotator(0.0f, bDoorIsOpen ? 90.0f : -90.0f, 0.0f));
		PromptText = FText::FromString(bDoorIsOpen ? TEXT("CLOSE DOOR") : TEXT("OPEN DOOR"));
		break;

	case EStreetLifePropKind::StreetBench:
		if (AStreetLifeCharacter* Char = Cast<AStreetLifeCharacter>(Interactor))
		{
			Char->RestoreStamina(35.0f);
			if (GI)
			{
				FStreetLifeNotificationData Note;
				Note.Type = EStreetLifeNotificationType::GeneralWarning;
				Note.Title = FText::FromString(TEXT("RESTED AT BENCH"));
				Note.Message = FText::FromString(TEXT("Stamina restored."));
				Note.DurationSeconds = 2.5f;
				GI->PostNotification(Note);
			}
		}
		break;
	}
}
