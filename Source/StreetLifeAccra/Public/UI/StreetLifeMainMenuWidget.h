#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeMainMenuWidget.generated.h"

class UButton;
class UTextBlock;
class UWidgetSwitcher;
class UWidgetAnimation;
class UStreetLifeConfirmationDialog;
class UStreetLifeSettingsWidget;
class UStreetLifeNewGameWidget;
class UStreetLifeCharacterCreationWidget;

UCLASS()
class STREETLIFEACCRA_API UStreetLifeMainMenuWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;

	// Menu Action Callbacks
	UFUNCTION(BlueprintCallable, Category = "MainMenu|Actions")
	void OnNewGameClicked();

	UFUNCTION(BlueprintCallable, Category = "MainMenu|Actions")
	void OnContinueClicked();

	UFUNCTION(BlueprintCallable, Category = "MainMenu|Actions")
	void OnLoadGameClicked();

	UFUNCTION(BlueprintCallable, Category = "MainMenu|Actions")
	void OnSettingsClicked();

	UFUNCTION(BlueprintCallable, Category = "MainMenu|Actions")
	void OnCreditsClicked();

	UFUNCTION(BlueprintCallable, Category = "MainMenu|Actions")
	void OnExitClicked();

	UFUNCTION(BlueprintCallable, Category = "MainMenu|Navigation")
	void ReturnToMainButtons();

protected:
	// UMG Widget Bindings
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_NewGame;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Continue;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_LoadGame;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Settings;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Credits;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Exit;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_Tagline;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_Version;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UWidgetSwitcher> SubPanelSwitcher;

	// Sub-Widget Classes for Dynamic Panels
	UPROPERTY(EditDefaultsOnly, Category = "MainMenu|SubWidgets")
	TSubclassOf<UStreetLifeNewGameWidget> NewGameWidgetClass;

	UPROPERTY(EditDefaultsOnly, Category = "MainMenu|SubWidgets")
	TSubclassOf<UStreetLifeCharacterCreationWidget> CharacterCreationWidgetClass;

	UPROPERTY(EditDefaultsOnly, Category = "MainMenu|SubWidgets")
	TSubclassOf<UStreetLifeSettingsWidget> SettingsWidgetClass;

	UPROPERTY(EditDefaultsOnly, Category = "MainMenu|SubWidgets")
	TSubclassOf<UStreetLifeConfirmationDialog> ConfirmationDialogClass;

	// Audio Cues
	UPROPERTY(EditDefaultsOnly, Category = "MainMenu|Audio")
	TObjectPtr<USoundBase> Sound_Hover;

	UPROPERTY(EditDefaultsOnly, Category = "MainMenu|Audio")
	TObjectPtr<USoundBase> Sound_Select;

	UPROPERTY(EditDefaultsOnly, Category = "MainMenu|Audio")
	TObjectPtr<USoundBase> Sound_Back;

	// Blueprint Implementable Animations
	UFUNCTION(BlueprintImplementableEvent, Category = "MainMenu|Animation")
	void PlayMenuIntroAnim();

	UFUNCTION(BlueprintImplementableEvent, Category = "MainMenu|Animation")
	void PlayTransitionToPanelAnim(int32 TargetPanelIndex);

	UFUNCTION(BlueprintImplementableEvent, Category = "MainMenu|Animation")
	void PlayMenuFadeOutAnim();

	UFUNCTION()
	void HandleExitConfirmed();

	UFUNCTION()
	void HandleExitCancelled();

	void PlaySoundHover();
	void PlaySoundSelect();
};
