#include "UI/StreetLifeNewGameWidget.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Kismet/GameplayStatics.h"
#include "StreetLifeGameInstance.h"
#include "UI/StreetLifeCharacterCreationWidget.h"

void UStreetLifeNewGameWidget::NativeConstruct()
{
	Super::NativeConstruct();

	SelectedOriginIndex = 0;

	if (Btn_OriginMakola) Btn_OriginMakola->OnClicked.AddDynamic(this, &UStreetLifeNewGameWidget::HandleOriginMakolaClicked);
	if (Btn_OriginJamestown) Btn_OriginJamestown->OnClicked.AddDynamic(this, &UStreetLifeNewGameWidget::HandleOriginJamestownClicked);
	if (Btn_Proceed) Btn_Proceed->OnClicked.AddDynamic(this, &UStreetLifeNewGameWidget::ProceedToCharacterCreation);
	if (Btn_Back) Btn_Back->OnClicked.AddDynamic(this, &UStreetLifeNewGameWidget::ReturnToMainMenu);

	if (Text_PrologueTitle)
	{
		Text_PrologueTitle->SetText(FText::FromString(TEXT("ARRIVAL IN ACCRA")));
	}

	SelectOriginPreset(0);
}

void UStreetLifeNewGameWidget::HandleOriginMakolaClicked()
{
	SelectOriginPreset(0);
}

void UStreetLifeNewGameWidget::HandleOriginJamestownClicked()
{
	SelectOriginPreset(1);
}

void UStreetLifeNewGameWidget::SelectOriginPreset(int32 OriginIndex)
{
	SelectedOriginIndex = FMath::Clamp(OriginIndex, 0, 1);

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());

	if (SelectedOriginIndex == 0)
	{
		if (Text_PrologueStory)
		{
			Text_PrologueStory->SetText(FText::FromString(TEXT(
				"You step off the tro-tro near Makola Market with GHS 350 in your pocket and Uncle Kwesi's number "
				"scribbled on a receipt. Earn respect through honest deliveries, street trade, and sharp choices."
			)));
		}
		if (Text_StartingDistrict)
		{
			Text_StartingDistrict->SetText(FText::FromString(TEXT("START LOCATION: OSU / MAKOLA TRANSIT")));
		}
		if (Text_StartingBalance)
		{
			Text_StartingBalance->SetText(FText::FromString(TEXT("STARTING FUNDS: GHS 350")));
		}
		if (GI)
		{
			GI->SetCurrentDistrict(FText::FromString(TEXT("OSU - OXFORD STREET")));
		}
	}
	else
	{
		if (Text_PrologueStory)
		{
			Text_PrologueStory->SetText(FText::FromString(TEXT(
				"You arrive at Jamestown Harbor looking for opportunity along the coast. Work local contracts, "
				"build connections with neighborhood leaders, and carve your name across Accra."
			)));
		}
		if (Text_StartingDistrict)
		{
			Text_StartingDistrict->SetText(FText::FromString(TEXT("START LOCATION: JAMESTOWN HARBOR")));
		}
		if (Text_StartingBalance)
		{
			Text_StartingBalance->SetText(FText::FromString(TEXT("STARTING FUNDS: GHS 250")));
		}
		if (GI)
		{
			GI->SetCurrentDistrict(FText::FromString(TEXT("JAMESTOWN HARBOR")));
		}
	}

	OnOriginSelected.Broadcast(SelectedOriginIndex);
}

void UStreetLifeNewGameWidget::ProceedToCharacterCreation()
{
	if (CharacterCreationWidgetClass)
	{
		UStreetLifeCharacterCreationWidget* CharWidget = CreateWidget<UStreetLifeCharacterCreationWidget>(this, CharacterCreationWidgetClass);
		if (CharWidget)
		{
			CharWidget->OnCreationCancelled.AddDynamic(this, &UStreetLifeNewGameWidget::HandleCharacterCreationCancelled);
			CharWidget->AddToViewport(15);
			SetVisibility(ESlateVisibility::Collapsed);
			return;
		}
	}

	UGameplayStatics::OpenLevel(GetWorld(), FName(TEXT("MAP_AccraCity_Central")));
}

void UStreetLifeNewGameWidget::HandleCharacterCreationCancelled()
{
	SetVisibility(ESlateVisibility::Visible);
}

void UStreetLifeNewGameWidget::ReturnToMainMenu()
{
	OnBackToMainMenu.Broadcast();
	RemoveFromParent();
}
