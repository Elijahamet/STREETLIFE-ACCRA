#include "UI/StreetLifeConfirmationDialog.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"

void UStreetLifeConfirmationDialog::NativeConstruct()
{
	Super::NativeConstruct();

	if (Btn_Confirm)
	{
		Btn_Confirm->OnClicked.AddDynamic(this, &UStreetLifeConfirmationDialog::HandleConfirmClicked);
	}
	if (Btn_Cancel)
	{
		Btn_Cancel->OnClicked.AddDynamic(this, &UStreetLifeConfirmationDialog::HandleCancelClicked);
	}
}

void UStreetLifeConfirmationDialog::SetupDialog(const FText& InTitle, const FText& InMessage, const FText& InConfirmLabel, const FText& InCancelLabel)
{
	if (Text_DialogTitle)
	{
		Text_DialogTitle->SetText(InTitle);
	}
	if (Text_DialogMessage)
	{
		Text_DialogMessage->SetText(InMessage);
	}
	if (Text_ConfirmLabel)
	{
		Text_ConfirmLabel->SetText(InConfirmLabel.IsEmpty() ? FText::FromString(TEXT("CONFIRM")) : InConfirmLabel);
	}
	if (Text_CancelLabel)
	{
		Text_CancelLabel->SetText(InCancelLabel.IsEmpty() ? FText::FromString(TEXT("CANCEL")) : InCancelLabel);
	}
}

void UStreetLifeConfirmationDialog::HandleConfirmClicked()
{
	OnConfirmed.Broadcast();
	RemoveFromParent();
}

void UStreetLifeConfirmationDialog::HandleCancelClicked()
{
	OnCancelled.Broadcast();
	RemoveFromParent();
}
