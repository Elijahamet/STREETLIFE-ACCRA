#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeNotificationWidget.generated.h"

class UTextBlock;
class UImage;
class UBorder;

UCLASS()
class STREETLIFEACCRA_API UStreetLifeNotificationWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

	UFUNCTION(BlueprintCallable, Category = "Notification")
	void EnqueueNotification(const FStreetLifeNotificationData& NewNotification);

	UFUNCTION(BlueprintImplementableEvent, Category = "Notification|Animation")
	void PlayNotificationInAnim();

	UFUNCTION(BlueprintImplementableEvent, Category = "Notification|Animation")
	void PlayNotificationOutAnim();

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UBorder> NotificationBanner;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_NotificationType;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_NotificationTitle;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_NotificationMessage;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_NotificationValue;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UImage> Img_NotificationIcon;

	UPROPERTY(EditDefaultsOnly, Category = "Notification|Audio")
	TObjectPtr<USoundBase> Sound_NotifyInfo;

	UPROPERTY(EditDefaultsOnly, Category = "Notification|Audio")
	TObjectPtr<USoundBase> Sound_NotifySuccess;

	UPROPERTY(EditDefaultsOnly, Category = "Notification|Audio")
	TObjectPtr<USoundBase> Sound_NotifyWarning;

	TArray<FStreetLifeNotificationData> NotificationQueue;
	bool bIsDisplayingNotification;
	float CurrentDisplayTimer;
	float CurrentNotificationDuration;

	void ShowNextNotification();
	void DismissCurrentNotification();
};
