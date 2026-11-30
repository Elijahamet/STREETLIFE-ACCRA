#include "UI/StreetLifeDialogueWidget.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/VerticalBox.h"
#include "Components/Button.h"

void UStreetLifeDialogueWidget::NativeConstruct()
{
	Super::NativeConstruct();

	if (Btn_Continue)
	{
		Btn_Continue->OnClicked.AddDynamic(this, &UStreetLifeDialogueWidget::HandleContinueClicked);
	}
	if (Btn_ExitDialogue)
	{
		Btn_ExitDialogue->OnClicked.AddDynamic(this, &UStreetLifeDialogueWidget::EndDialogue);
	}
}

void UStreetLifeDialogueWidget::DisplayNode(const FStreetLifeDialogueNode& Node)
{
	CurrentNode = Node;

	if (Text_SpeakerName)
	{
		Text_SpeakerName->SetText(Node.SpeakerName);
	}

	if (Text_DialogueContent)
	{
		Text_DialogueContent->SetText(Node.DialogueText);
	}

	if (ChoicesContainer)
	{
		ChoicesContainer->ClearChildren();

		if (Node.Choices.Num() > 0)
		{
			if (Btn_Continue) Btn_Continue->SetVisibility(ESlateVisibility::Collapsed);

			for (int32 i = 0; i < Node.Choices.Num(); ++i)
			{
				const FStreetLifeDialogueChoice& Choice = Node.Choices[i];
				UTextBlock* ChoiceText = NewObject<UTextBlock>(this);

				FString FormattedText = FString::Printf(TEXT("[%d] %s"), i + 1, *Choice.ChoiceText.ToString());
				ChoiceText->SetText(FText::FromString(FormattedText));

				ChoicesContainer->AddChild(ChoiceText);
			}
		}
		else
		{
			if (Btn_Continue) Btn_Continue->SetVisibility(ESlateVisibility::Visible);
		}
	}
}

void UStreetLifeDialogueWidget::HandleChoiceClicked(FName TargetChoiceID)
{
	OnChoiceSelected.Broadcast(TargetChoiceID);
}

void UStreetLifeDialogueWidget::HandleContinueClicked()
{
	if (CurrentNode.Choices.Num() > 0)
	{
		HandleChoiceClicked(CurrentNode.Choices[0].ChoiceID);
	}
	else
	{
		EndDialogue();
	}
}

void UStreetLifeDialogueWidget::EndDialogue()
{
	OnDialogueEnded.Broadcast();
	RemoveFromParent();
}
