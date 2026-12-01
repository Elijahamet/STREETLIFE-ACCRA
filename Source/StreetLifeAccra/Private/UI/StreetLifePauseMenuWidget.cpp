#include "UI/StreetLifePauseMenuWidget.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Kismet/GameplayStatics.h"
#include "StreetLifeGameInstance.h"
#include "StreetLifePlayerController.h"
#include "UI/StreetLifeConfirmationDialog.h"
#include "UI/StreetLifeSettingsWidget.h"

void UStreetLifePauseMenuWidget::NativeConstruct()
{
	Super::NativeConstruct();

	if (Btn_Resume) Btn_Resume->OnClicked.AddDynamic(this, &UStreetLifePauseMenuWidget::OnResumeClicked);
	if (Btn_Map) Btn_Map->OnClicked.AddDynamic(this, &UStreetLifePauseMenuWidget::OnMapClicked);
	if (Btn_Missions) Btn_Missions->OnClicked.AddDynamic(this, &UStreetLifePauseMenuWidget::OnMissionsClicked);
	if (Btn_Character) Btn_Character->OnClicked.AddDynamic(this, &UStreetLifePauseMenuWidget::OnCharacterClicked);
	if (Btn_Inventory) Btn_Inventory->OnClicked.AddDynamic(this, &UStreetLifePauseMenuWidget::OnInventoryClicked);
	if (Btn_Settings) Btn_Settings->OnClicked.AddDynamic(this, &UStreetLifePauseMenuWidget::OnSettingsClicked);
	if (Btn_SaveGame) Btn_SaveGame->OnClicked.AddDynamic(this, &UStreetLifePauseMenuWidget::OnSaveGameClicked);
	if (Btn_MainMenu) Btn_MainMenu->OnClicked.AddDynamic(this, &UStreetLifePauseMenuWidget::OnMainMenuClicked);

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		if (Text_PlayerDistrict)
		{
			Text_PlayerDistrict->SetText(GI->GetCurrentDistrict());
		}
		if (Text_PlayerWallet)
		{
			FString WalletStr = FString::Printf(TEXT("GHS %s"), *FText::AsNumber(GI->GetPlayerMoney()).ToString());
			Text_PlayerWallet->SetText(FText::FromString(WalletStr));
		}
		if (Sound_Open)
		{
			GI->PlayUISound(Sound_Open);
		}
	}

	PlayPauseOpenAnim();
}

void UStreetLifePauseMenuWidget::OnResumeClicked()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && Sound_Close)
	{
		GI->PlayUISound(Sound_Close);
	}
	PlayPauseCloseAnim();

	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
	if (PC)
	{
		PC->TogglePauseMenu();
	}
	else
	{
		UGameplayStatics::SetGamePaused(GetWorld(), false);
		RemoveFromParent();
	}
}

void UStreetLifePauseMenuWidget::OnMapClicked()
{
	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
	if (PC)
	{
		PC->TogglePauseMenu();
		PC->ToggleWorldMap();
	}
}

void UStreetLifePauseMenuWidget::OnMissionsClicked()
{
	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
	if (PC)
	{
		PC->TogglePauseMenu();
		PC->ToggleMissions();
	}
}

void UStreetLifePauseMenuWidget::OnCharacterClicked()
{
	// Shows character profile / status modal
}

void UStreetLifePauseMenuWidget::OnInventoryClicked()
{
	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
	if (PC)
	{
		PC->TogglePauseMenu();
		PC->ToggleInventory();
	}
}

void UStreetLifePauseMenuWidget::OnSettingsClicked()
{
	if (SettingsWidgetClass)
	{
		UStreetLifeSettingsWidget* SettingsWidget = CreateWidget<UStreetLifeSettingsWidget>(this, SettingsWidgetClass);
		if (SettingsWidget)
		{
			SettingsWidget->AddToViewport(150);
		}
	}
}

void UStreetLifePauseMenuWidget::OnSaveGameClicked()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		bool bSuccess = GI->SaveGameData(TEXT("StreetLifeSave_01"));
		if (Text_SaveStatus)
		{
			Text_SaveStatus->SetText(bSuccess ? FText::FromString(TEXT("GAME SAVED SUCCESSFULLY")) : FText::FromString(TEXT("SAVE FAILED")));
			Text_SaveStatus->SetVisibility(ESlateVisibility::Visible);
		}
	}
}

void UStreetLifePauseMenuWidget::OnMainMenuClicked()
{
	if (ConfirmationDialogClass)
	{
		UStreetLifeConfirmationDialog* Dialog = CreateWidget<UStreetLifeConfirmationDialog>(this, ConfirmationDialogClass);
		if (Dialog)
		{
			Dialog->SetupDialog(
				FText::FromString(TEXT("RETURN TO MAIN MENU?")),
				FText::FromString(TEXT("Any unsaved progress since your last checkpoint or manual save will be lost.")),
				FText::FromString(TEXT("QUIT TO MENU")),
				FText::FromString(TEXT("STAY IN GAME"))
			);
			Dialog->OnConfirmed.AddDynamic(this, &UStreetLifePauseMenuWidget::HandleReturnToMainMenuConfirmed);
			Dialog->AddToViewport(200);
		}
	}
	else
	{
		HandleReturnToMainMenuConfirmed();
	}
}

void UStreetLifePauseMenuWidget::HandleReturnToMainMenuConfirmed()
{
	UGameplayStatics::SetGamePaused(GetWorld(), false);
	UGameplayStatics::OpenLevel(GetWorld(), FName(TEXT("MAP_MainMenu_Cinematic")));
}
