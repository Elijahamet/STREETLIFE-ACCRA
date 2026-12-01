#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeNewGameWidget.generated.h"

class UButton;
class UTextBlock;
class UStreetLifeCharacterCreationWidget;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnNewGameBackSignature);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnNewGameOriginSelectedSignature, int32, OriginIndex);

UCLASS()
class STREETLIFEACCRA_API UStreetLifeNewGameWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;

	UFUNCTION(BlueprintCallable, Category = "NewGame")
	void SelectOriginPreset(int32 OriginIndex);

	UFUNCTION(BlueprintCallable, Category = "NewGame")
	void ProceedToCharacterCreation();

	UFUNCTION(BlueprintCallable, Category = "NewGame")
	void ReturnToMainMenu();

	UPROPERTY(BlueprintAssignable, Category = "NewGame|Events")
	FOnNewGameBackSignature OnBackToMainMenu;

	UPROPERTY(BlueprintAssignable, Category = "NewGame|Events")
	FOnNewGameOriginSelectedSignature OnOriginSelected;

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_PrologueTitle;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_PrologueStory;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_StartingDistrict;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_StartingBalance;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UButton> Btn_OriginMakola;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UButton> Btn_OriginJamestown;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Proceed;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Back;

	UPROPERTY(EditDefaultsOnly, Category = "NewGame|Flow")
	TSubclassOf<UStreetLifeCharacterCreationWidget> CharacterCreationWidgetClass;

	UFUNCTION()
	void HandleOriginMakolaClicked();

	UFUNCTION()
	void HandleOriginJamestownClicked();

	UFUNCTION()
	void HandleCharacterCreationCancelled();

private:
	int32 SelectedOriginIndex;
};
