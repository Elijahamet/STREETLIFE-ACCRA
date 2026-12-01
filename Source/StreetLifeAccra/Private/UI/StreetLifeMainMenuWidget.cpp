#include "UI/StreetLifeMainMenuWidget.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/WidgetSwitcher.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "StreetLifeGameInstance.h"
#include "UI/StreetLifeNewGameWidget.h"
#include "UI/StreetLifeCharacterCreationWidget.h"
#include "UI/StreetLifeSettingsWidget.h"
#include "UI/StreetLifeConfirmationDialog.h"

void UStreetLifeMainMenuWidget::NativeConstruct()
{
	Super::NativeConstruct();

	if (Btn_NewGame) Btn_NewGame->OnClicked.AddDynamic(this, &UStreetLifeMainMenuWidget::OnNewGameClicked);
	if (Btn_Continue) Btn_Continue->OnClicked.AddDynamic(this, &UStreetLifeMainMenuWidget::OnContinueClicked);
	if (Btn_LoadGame) Btn_LoadGame->OnClicked.AddDynamic(this, &UStreetLifeMainMenuWidget::OnLoadGameClicked);
	if (Btn_Settings) Btn_Settings->OnClicked.AddDynamic(this, &UStreetLifeMainMenuWidget::OnSettingsClicked);
	if (Btn_Credits) Btn_Credits->OnClicked.AddDynamic(this, &UStreetLifeMainMenuWidget::OnCreditsClicked);
	if (Btn_Exit) Btn_Exit->OnClicked.AddDynamic(this, &UStreetLifeMainMenuWidget::OnExitClicked);

	// Check if continue should be enabled
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && Btn_Continue)
	{
		bool bHasSave = GI->DoesSaveExist(TEXT("StreetLifeSave_01"));
		Btn_Continue->SetIsEnabled(bHasSave);
	}

	PlayMenuIntroAnim();
}

void UStreetLifeMainMenuWidget::NativeDestruct()
{
	Super::NativeDestruct();
}

void UStreetLifeMainMenuWidget::OnNewGameClicked()
{
	PlaySoundSelect();

	if (NewGameWidgetClass)
	{
		UStreetLifeNewGameWidget* NewGameWidget = CreateWidget<UStreetLifeNewGameWidget>(this, NewGameWidgetClass);
		if (NewGameWidget)
		{
			NewGameWidget->AddToViewport(10);
			NewGameWidget->OnBackToMainMenu.AddDynamic(this, &UStreetLifeMainMenuWidget::ReturnToMainButtons);
			return;
		}
	}

	if (CharacterCreationWidgetClass)
	{
		UStreetLifeCharacterCreationWidget* CharWidget = CreateWidget<UStreetLifeCharacterCreationWidget>(this, CharacterCreationWidgetClass);
		if (CharWidget)
		{
			CharWidget->AddToViewport(10);
			CharWidget->OnCreationCancelled.AddDynamic(this, &UStreetLifeMainMenuWidget::ReturnToMainButtons);
		}
	}
	else
	{
		// Fallback: direct level transition
		UGameplayStatics::OpenLevel(GetWorld(), FName(TEXT("MAP_AccraCity_Central")));
	}
}

void UStreetLifeMainMenuWidget::OnContinueClicked()
{
	PlaySoundSelect();
	PlayMenuFadeOutAnim();
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		GI->LoadGameData(TEXT("StreetLifeSave_01"));
	}
	UGameplayStatics::OpenLevel(GetWorld(), FName(TEXT("MAP_AccraCity_Central")));
}

void UStreetLifeMainMenuWidget::OnLoadGameClicked()
{
	PlaySoundSelect();
	// Switches to Load Game slot browser or sub-panel
	if (SubPanelSwitcher)
	{
		SubPanelSwitcher->SetActiveWidgetIndex(1);
	}
}

void UStreetLifeMainMenuWidget::OnSettingsClicked()
{
	PlaySoundSelect();
	if (SettingsWidgetClass)
	{
		UStreetLifeSettingsWidget* SettingsWidget = CreateWidget<UStreetLifeSettingsWidget>(this, SettingsWidgetClass);
		if (SettingsWidget)
		{
			SettingsWidget->AddToViewport(20);
		}
	}
	else if (SubPanelSwitcher)
	{
		SubPanelSwitcher->SetActiveWidgetIndex(2);
	}
}

void UStreetLifeMainMenuWidget::OnCreditsClicked()
{
	PlaySoundSelect();
	if (SubPanelSwitcher)
	{
		SubPanelSwitcher->SetActiveWidgetIndex(3);
	}
}

void UStreetLifeMainMenuWidget::OnExitClicked()
{
	PlaySoundSelect();
	if (ConfirmationDialogClass)
	{
		UStreetLifeConfirmationDialog* Dialog = CreateWidget<UStreetLifeConfirmationDialog>(this, ConfirmationDialogClass);
		if (Dialog)
		{
			Dialog->SetupDialog(
				FText::FromString(TEXT("LEAVE ACCRA?")),
				FText::FromString(TEXT("Are you sure you want to exit to desktop? Unsaved progress will be lost.")),
				FText::FromString(TEXT("EXIT GAME")),
				FText::FromString(TEXT("CANCEL"))
			);
			Dialog->OnConfirmed.AddDynamic(this, &UStreetLifeMainMenuWidget::HandleExitConfirmed);
			Dialog->OnCancelled.AddDynamic(this, &UStreetLifeMainMenuWidget::HandleExitCancelled);
			Dialog->AddToViewport(100);
		}
	}
	else
	{
		HandleExitConfirmed();
	}
}

void UStreetLifeMainMenuWidget::HandleExitConfirmed()
{
	UKismetSystemLibrary::QuitGame(GetWorld(), GetOwningPlayer(), EQuitPreference::Quit, false);
}

void UStreetLifeMainMenuWidget::HandleExitCancelled()
{
	PlaySoundHover();
}

void UStreetLifeMainMenuWidget::ReturnToMainButtons()
{
	PlaySoundHover();
	if (SubPanelSwitcher)
	{
		SubPanelSwitcher->SetActiveWidgetIndex(0);
	}
}

void UStreetLifeMainMenuWidget::PlaySoundHover()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && Sound_Hover)
	{
		GI->PlayUISound(Sound_Hover);
	}
}

void UStreetLifeMainMenuWidget::PlaySoundSelect()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && Sound_Select)
	{
		GI->PlayUISound(Sound_Select);
	}
}
