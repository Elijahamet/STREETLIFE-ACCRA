#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeDialogueWidget.generated.h"

class UTextBlock;
class UImage;
class UVerticalBox;
class UButton;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnDialogueChoiceSelectedSignature, FName, ChoiceID);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnDialogueEndedSignature);

UCLASS()
class STREETLIFEACCRA_API UStreetLifeDialogueWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

	UFUNCTION(BlueprintCallable, Category = "Dialogue")
	void DisplayNode(const FStreetLifeDialogueNode& Node);

	UFUNCTION(BlueprintCallable, Category = "Dialogue")
	void SkipTypewriterReveal();

	UFUNCTION(BlueprintCallable, Category = "Dialogue")
	void EndDialogue();

	UPROPERTY(BlueprintAssignable, Category = "Dialogue|Events")
	FOnDialogueChoiceSelectedSignature OnChoiceSelected;

	UPROPERTY(BlueprintAssignable, Category = "Dialogue|Events")
	FOnDialogueEndedSignature OnDialogueEnded;

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_SpeakerName;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_DialogueContent;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UImage> Img_SpeakerPortrait;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UVerticalBox> ChoicesContainer;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Continue;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UButton> Btn_ExitDialogue;

	UFUNCTION(BlueprintImplementableEvent, Category = "Dialogue|Animation")
	void PlayDialogueOpenAnim();

	UFUNCTION(BlueprintImplementableEvent, Category = "Dialogue|Animation")
	void PlayDialogueCloseAnim();

	FStreetLifeDialogueNode CurrentNode;
	FString FullDialogueString;
	int32 RevealedCharCount;
	float TypewriterAccumulator;
	bool bIsRevealingText;

	UFUNCTION()
	void HandleChoiceClicked(FName TargetChoiceID);

	UFUNCTION()
	void HandleContinueClicked();
};
