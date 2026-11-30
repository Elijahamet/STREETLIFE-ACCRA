#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeConfirmationDialog.generated.h"

class UButton;
class UTextBlock;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnConfirmationResponseSignature);

UCLASS()
class STREETLIFEACCRA_API UStreetLifeConfirmationDialog : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;

	UFUNCTION(BlueprintCallable, Category = "Dialog")
	void SetupDialog(const FText& InTitle, const FText& InMessage, const FText& InConfirmLabel, const FText& InCancelLabel);

	UPROPERTY(BlueprintAssignable, Category = "Dialog|Events")
	FOnConfirmationResponseSignature OnConfirmed;

	UPROPERTY(BlueprintAssignable, Category = "Dialog|Events")
	FOnConfirmationResponseSignature OnCancelled;

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_DialogTitle;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_DialogMessage;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Confirm;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_ConfirmLabel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Cancel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_CancelLabel;

	UFUNCTION()
	void HandleConfirmClicked();

	UFUNCTION()
	void HandleCancelClicked();
};
