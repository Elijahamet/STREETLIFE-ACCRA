#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Sound/SoundBase.h"
#include "StreetLifePauseMenuWidget.generated.h"

class UButton;
class UTextBlock;
class UWidgetSwitcher;
class UStreetLifeConfirmationDialog;
class UStreetLifeSettingsWidget;

UCLASS()
class STREETLIFEACCRA_API UStreetLifePauseMenuWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;

	// Pause Actions
	UFUNCTION(BlueprintCallable, Category = "PauseMenu")
	void OnResumeClicked();

	UFUNCTION(BlueprintCallable, Category = "PauseMenu")
	void OnMapClicked();

	UFUNCTION(BlueprintCallable, Category = "PauseMenu")
	void OnMissionsClicked();

	UFUNCTION(BlueprintCallable, Category = "PauseMenu")
	void OnCharacterClicked();

	UFUNCTION(BlueprintCallable, Category = "PauseMenu")
	void OnInventoryClicked();

	UFUNCTION(BlueprintCallable, Category = "PauseMenu")
	void OnSettingsClicked();

	UFUNCTION(BlueprintCallable, Category = "PauseMenu")
	void OnSaveGameClicked();

	UFUNCTION(BlueprintCallable, Category = "PauseMenu")
	void OnMainMenuClicked();

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Resume;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Map;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Missions;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Character;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Inventory;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Settings;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_SaveGame;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_MainMenu;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_SaveStatus;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_PlayerDistrict;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_PlayerWallet;

	UPROPERTY(EditDefaultsOnly, Category = "PauseMenu|Classes")
	TSubclassOf<UStreetLifeConfirmationDialog> ConfirmationDialogClass;

	UPROPERTY(EditDefaultsOnly, Category = "PauseMenu|Classes")
	TSubclassOf<UStreetLifeSettingsWidget> SettingsWidgetClass;

	UPROPERTY(EditDefaultsOnly, Category = "PauseMenu|Audio")
	TObjectPtr<USoundBase> Sound_Open;

	UPROPERTY(EditDefaultsOnly, Category = "PauseMenu|Audio")
	TObjectPtr<USoundBase> Sound_Select;

	UPROPERTY(EditDefaultsOnly, Category = "PauseMenu|Audio")
	TObjectPtr<USoundBase> Sound_Close;

	UFUNCTION(BlueprintImplementableEvent, Category = "PauseMenu|Animation")
	void PlayPauseOpenAnim();

	UFUNCTION(BlueprintImplementableEvent, Category = "PauseMenu|Animation")
	void PlayPauseCloseAnim();

	UFUNCTION()
	void HandleReturnToMainMenuConfirmed();
};
