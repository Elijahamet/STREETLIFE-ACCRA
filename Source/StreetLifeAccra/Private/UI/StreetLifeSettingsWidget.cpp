#include "UI/StreetLifeSettingsWidget.h"
#include "Components/Button.h"
#include "Components/Slider.h"
#include "Components/CheckBox.h"
#include "Components/ComboBoxString.h"
#include "Components/WidgetSwitcher.h"
#include "GameFramework/GameUserSettings.h"
#include "Engine/Engine.h"
#include "StreetLifeGameInstance.h"

void UStreetLifeSettingsWidget::NativeConstruct()
{
	Super::NativeConstruct();

	if (Tab_Display) Tab_Display->OnClicked.AddDynamic(this, &UStreetLifeSettingsWidget::HandleTabDisplayClicked);
	if (Tab_Graphics) Tab_Graphics->OnClicked.AddDynamic(this, &UStreetLifeSettingsWidget::HandleTabGraphicsClicked);
	if (Tab_Audio) Tab_Audio->OnClicked.AddDynamic(this, &UStreetLifeSettingsWidget::HandleTabAudioClicked);
	if (Tab_Controls) Tab_Controls->OnClicked.AddDynamic(this, &UStreetLifeSettingsWidget::HandleTabControlsClicked);
	if (Tab_Gameplay) Tab_Gameplay->OnClicked.AddDynamic(this, &UStreetLifeSettingsWidget::HandleTabGameplayClicked);

	if (Btn_Apply) Btn_Apply->OnClicked.AddDynamic(this, &UStreetLifeSettingsWidget::ApplySettings);
	if (Btn_ResetDefaults) Btn_ResetDefaults->OnClicked.AddDynamic(this, &UStreetLifeSettingsWidget::ResetToDefaults);
	if (Btn_Close) Btn_Close->OnClicked.AddDynamic(this, &UStreetLifeSettingsWidget::CloseSettings);

	LoadCurrentEngineSettings();
}

void UStreetLifeSettingsWidget::HandleTabDisplayClicked() { SwitchTab(0); }
void UStreetLifeSettingsWidget::HandleTabGraphicsClicked() { SwitchTab(1); }
void UStreetLifeSettingsWidget::HandleTabAudioClicked() { SwitchTab(2); }
void UStreetLifeSettingsWidget::HandleTabControlsClicked() { SwitchTab(3); }
void UStreetLifeSettingsWidget::HandleTabGameplayClicked() { SwitchTab(4); }

void UStreetLifeSettingsWidget::SwitchTab(int32 TabIndex)
{
	if (CategorySwitcher)
	{
		CategorySwitcher->SetActiveWidgetIndex(TabIndex);
	}
}

void UStreetLifeSettingsWidget::LoadCurrentEngineSettings()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		CurrentSettings = GI->GetSettings();
	}

	UGameUserSettings* EngineSettings = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (EngineSettings)
	{
		if (Check_VSync) Check_VSync->SetIsChecked(EngineSettings->IsVSyncEnabled());
		if (Combo_OverallQuality) Combo_OverallQuality->SetSelectedIndex(EngineSettings->GetOverallScalabilityLevel());
	}

	if (Slider_MasterVolume) Slider_MasterVolume->SetValue(CurrentSettings.MasterVolume);
	if (Slider_MusicVolume) Slider_MusicVolume->SetValue(CurrentSettings.MusicVolume);
	if (Slider_SFXVolume) Slider_SFXVolume->SetValue(CurrentSettings.SFXVolume);
	if (Slider_DialogueVolume) Slider_DialogueVolume->SetValue(CurrentSettings.DialogueVolume);

	if (Slider_MouseSensitivity) Slider_MouseSensitivity->SetValue(CurrentSettings.MouseSensitivity);
	if (Check_InvertY) Check_InvertY->SetIsChecked(CurrentSettings.bInvertYAxis);
	if (Check_Subtitles) Check_Subtitles->SetIsChecked(CurrentSettings.bSubtitlesEnabled);
}

void UStreetLifeSettingsWidget::ApplySettings()
{
	UGameUserSettings* EngineSettings = GEngine ? GEngine->GetGameUserSettings() : nullptr;

	if (Combo_Resolution)
	{
		FString SelectedRes = Combo_Resolution->GetSelectedOption();
		if (SelectedRes.Contains(TEXT("2560"))) { CurrentSettings.ResolutionWidth = 2560; CurrentSettings.ResolutionHeight = 1440; }
		else if (SelectedRes.Contains(TEXT("1280"))) { CurrentSettings.ResolutionWidth = 1280; CurrentSettings.ResolutionHeight = 720; }
		else { CurrentSettings.ResolutionWidth = 1920; CurrentSettings.ResolutionHeight = 1080; }
	}

	if (Check_VSync) CurrentSettings.bVSync = Check_VSync->IsChecked();
	if (Combo_OverallQuality) CurrentSettings.OverallQuality = Combo_OverallQuality->GetSelectedIndex();

	if (Slider_MasterVolume) CurrentSettings.MasterVolume = Slider_MasterVolume->GetValue();
	if (Slider_MusicVolume) CurrentSettings.MusicVolume = Slider_MusicVolume->GetValue();
	if (Slider_SFXVolume) CurrentSettings.SFXVolume = Slider_SFXVolume->GetValue();
	if (Slider_DialogueVolume) CurrentSettings.DialogueVolume = Slider_DialogueVolume->GetValue();

	if (Slider_MouseSensitivity) CurrentSettings.MouseSensitivity = Slider_MouseSensitivity->GetValue();
	if (Check_InvertY) CurrentSettings.bInvertYAxis = Check_InvertY->IsChecked();
	if (Check_Subtitles) CurrentSettings.bSubtitlesEnabled = Check_Subtitles->IsChecked();

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		GI->ApplyAndSaveSettings(CurrentSettings);
	}
}

void UStreetLifeSettingsWidget::ResetToDefaults()
{
	FStreetLifeSavedSettings Defaults;
	CurrentSettings = Defaults;
	LoadCurrentEngineSettings();
	ApplySettings();
}

void UStreetLifeSettingsWidget::CloseSettings()
{
	RemoveFromParent();
}
