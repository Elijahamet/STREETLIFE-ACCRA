#include "UI/StreetLifeDialogueWidget.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/VerticalBox.h"
#include "Components/Button.h"

void UStreetLifeDialogueWidget::NativeConstruct()
{
	Super::NativeConstruct();

	RevealedCharCount = 0;
	TypewriterAccumulator = 0.0f;
	bIsRevealingText = false;

	if (Btn_Continue)
	{
		Btn_Continue->OnClicked.AddDynamic(this, &UStreetLifeDialogueWidget::HandleContinueClicked);
	}
	if (Btn_ExitDialogue)
	{
		Btn_ExitDialogue->OnClicked.AddDynamic(this, &UStreetLifeDialogueWidget::EndDialogue);
	}

	PlayDialogueOpenAnim();
}

void UStreetLifeDialogueWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	if (!bIsRevealingText || !Text_DialogueContent)
	{
		return;
	}

	// Reveal ~45 characters per second for smooth readable AAA pacing
	TypewriterAccumulator += InDeltaTime * 45.0f;
	if (TypewriterAccumulator >= 1.0f)
	{
		const int32 Step = (int32)TypewriterAccumulator;
		TypewriterAccumulator -= (float)Step;
		RevealedCharCount = FMath::Clamp(RevealedCharCount + Step, 0, FullDialogueString.Len());
		Text_DialogueContent->SetText(FText::FromString(FullDialogueString.Left(RevealedCharCount)));

		if (RevealedCharCount >= FullDialogueString.Len())
		{
			bIsRevealingText = false;
		}
	}
}

void UStreetLifeDialogueWidget::SkipTypewriterReveal()
{
	if (bIsRevealingText && Text_DialogueContent)
	{
		RevealedCharCount = FullDialogueString.Len();
		Text_DialogueContent->SetText(FText::FromString(FullDialogueString));
		bIsRevealingText = false;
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
		FullDialogueString = Node.DialogueText.ToString();
		RevealedCharCount = 0;
		TypewriterAccumulator = 0.0f;
		bIsRevealingText = !FullDialogueString.IsEmpty();
		Text_DialogueContent->SetText(FText::GetEmpty());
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
	if (bIsRevealingText)
	{
		SkipTypewriterReveal();
		return;
	}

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
	bIsRevealingText = false;
	PlayDialogueCloseAnim();
	OnDialogueEnded.Broadcast();
	RemoveFromParent();
}
