#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeSaveGame.h"
#include "StreetLifeSettingsWidget.generated.h"

class UButton;
class USlider;
class UCheckBox;
class UComboBoxString;
class UTextBlock;
class UWidgetSwitcher;

UCLASS()
class STREETLIFEACCRA_API UStreetLifeSettingsWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;

	// Tab Switching
	UFUNCTION(BlueprintCallable, Category = "Settings")
	void SwitchTab(int32 TabIndex); // 0=Display, 1=Graphics, 2=Audio, 3=Controls, 4=Gameplay

	// Actions
	UFUNCTION(BlueprintCallable, Category = "Settings")
	void ApplySettings();

	UFUNCTION(BlueprintCallable, Category = "Settings")
	void ResetToDefaults();

	UFUNCTION(BlueprintCallable, Category = "Settings")
	void CloseSettings();

protected:
	// Tabs
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Display;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Graphics;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Audio;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Controls;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Gameplay;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UWidgetSwitcher> CategorySwitcher;

	// Display Controls
	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UComboBoxString> Combo_Resolution;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UComboBoxString> Combo_WindowMode;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UCheckBox> Check_VSync;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<USlider> Slider_Brightness;

	// Graphics Controls
	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UComboBoxString> Combo_OverallQuality;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UComboBoxString> Combo_ShadowQuality;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UComboBoxString> Combo_TextureQuality;

	// Audio Controls
	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<USlider> Slider_MasterVolume;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<USlider> Slider_MusicVolume;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<USlider> Slider_SFXVolume;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<USlider> Slider_DialogueVolume;

	// Controls / Gameplay
	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<USlider> Slider_MouseSensitivity;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UCheckBox> Check_InvertY;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UCheckBox> Check_Subtitles;

	// Buttons
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Apply;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_ResetDefaults;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Close;

	UFUNCTION() void HandleTabDisplayClicked();
	UFUNCTION() void HandleTabGraphicsClicked();
	UFUNCTION() void HandleTabAudioClicked();
	UFUNCTION() void HandleTabControlsClicked();
	UFUNCTION() void HandleTabGameplayClicked();

	FStreetLifeSavedSettings CurrentSettings;

	void LoadCurrentEngineSettings();
};
