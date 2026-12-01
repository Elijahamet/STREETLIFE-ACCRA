#include "UI/StreetLifeNotificationWidget.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/Border.h"
#include "StreetLifeGameInstance.h"

void UStreetLifeNotificationWidget::NativeConstruct()
{
	Super::NativeConstruct();

	bIsDisplayingNotification = false;
	CurrentDisplayTimer = 0.0f;
	CurrentNotificationDuration = 4.0f;

	SetVisibility(ESlateVisibility::Collapsed);

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		GI->OnNotificationTriggered.AddDynamic(this, &UStreetLifeNotificationWidget::EnqueueNotification);
	}
}

void UStreetLifeNotificationWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	if (bIsDisplayingNotification)
	{
		CurrentDisplayTimer += InDeltaTime;
		if (CurrentDisplayTimer >= CurrentNotificationDuration)
		{
			DismissCurrentNotification();
		}
	}
}

void UStreetLifeNotificationWidget::EnqueueNotification(const FStreetLifeNotificationData& NewNotification)
{
	NotificationQueue.Add(NewNotification);
	if (!bIsDisplayingNotification)
	{
		ShowNextNotification();
	}
}

void UStreetLifeNotificationWidget::ShowNextNotification()
{
	if (NotificationQueue.Num() == 0)
	{
		bIsDisplayingNotification = false;
		SetVisibility(ESlateVisibility::Collapsed);
		return;
	}

	bIsDisplayingNotification = true;
	CurrentDisplayTimer = 0.0f;

	FStreetLifeNotificationData CurrentNote = NotificationQueue[0];
	NotificationQueue.RemoveAt(0);

	CurrentNotificationDuration = CurrentNote.DurationSeconds > 0.0f ? CurrentNote.DurationSeconds : 4.0f;

	SetVisibility(ESlateVisibility::Visible);

	// Determine styling by notification type
	FLinearColor AccentColor = FLinearColor(0.898f, 0.663f, 0.235f, 1.0f); // Gold default
	FString TypeBadge = TEXT("ALERT");

	switch (CurrentNote.Type)
	{
	case EStreetLifeNotificationType::MissionStarted:
		TypeBadge = TEXT("MISSION STARTED");
		AccentColor = FLinearColor(0.898f, 0.663f, 0.235f, 1.0f);
		break;
	case EStreetLifeNotificationType::MissionCompleted:
		TypeBadge = TEXT("MISSION COMPLETED");
		AccentColor = FLinearColor(0.063f, 0.725f, 0.506f, 1.0f);
		break;
	case EStreetLifeNotificationType::LocationDiscovered:
		TypeBadge = TEXT("NEW LOCATION");
		AccentColor = FLinearColor(0.220f, 0.741f, 0.973f, 1.0f);
		break;
	case EStreetLifeNotificationType::MoneyReceived:
		TypeBadge = TEXT("WALLET UPDATED");
		AccentColor = FLinearColor(0.063f, 0.725f, 0.506f, 1.0f);
		break;
	case EStreetLifeNotificationType::ItemCollected:
		TypeBadge = TEXT("ITEM COLLECTED");
		AccentColor = FLinearColor(0.600f, 0.600f, 0.650f, 1.0f);
		break;
	case EStreetLifeNotificationType::VehicleUnlocked:
		TypeBadge = TEXT("VEHICLE UNLOCKED");
		AccentColor = FLinearColor(0.898f, 0.663f, 0.235f, 1.0f);
		break;
	case EStreetLifeNotificationType::GeneralWarning:
		TypeBadge = TEXT("WARNING");
		AccentColor = FLinearColor(0.937f, 0.267f, 0.267f, 1.0f);
		break;
	}

	if (Text_NotificationType)
	{
		Text_NotificationType->SetText(FText::FromString(TypeBadge));
		Text_NotificationType->SetColorAndOpacity(FSlateColor(AccentColor));
	}

	if (Text_NotificationTitle)
	{
		Text_NotificationTitle->SetText(CurrentNote.Title);
	}

	if (Text_NotificationMessage)
	{
		Text_NotificationMessage->SetText(CurrentNote.Message);
	}

	if (Text_NotificationValue)
	{
		if (CurrentNote.AmountGHS > 0)
		{
			FString ValStr = FString::Printf(TEXT("+GH₵ %d"), CurrentNote.AmountGHS);
			Text_NotificationValue->SetText(FText::FromString(ValStr));
			Text_NotificationValue->SetVisibility(ESlateVisibility::Visible);
		}
		else
		{
			Text_NotificationValue->SetVisibility(ESlateVisibility::Collapsed);
		}
	}

	if (NotificationBanner)
	{
		NotificationBanner->SetBrushColor(FLinearColor(0.07f, 0.08f, 0.09f, 0.95f));
	}

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		USoundBase* Cue = Sound_NotifyInfo;
		if (CurrentNote.Type == EStreetLifeNotificationType::MissionCompleted || CurrentNote.Type == EStreetLifeNotificationType::MoneyReceived)
		{
			Cue = Sound_NotifySuccess ? Sound_NotifySuccess : Sound_NotifyInfo;
		}
		else if (CurrentNote.Type == EStreetLifeNotificationType::GeneralWarning)
		{
			Cue = Sound_NotifyWarning ? Sound_NotifyWarning : Sound_NotifyInfo;
		}
		if (Cue)
		{
			GI->PlayUISound(Cue);
		}
	}

	PlayNotificationInAnim();
}

void UStreetLifeNotificationWidget::DismissCurrentNotification()
{
	PlayNotificationOutAnim();
	bIsDisplayingNotification = false;

	if (NotificationQueue.Num() > 0)
	{
		ShowNextNotification();
	}
	else
	{
		SetVisibility(ESlateVisibility::Collapsed);
	}
}
