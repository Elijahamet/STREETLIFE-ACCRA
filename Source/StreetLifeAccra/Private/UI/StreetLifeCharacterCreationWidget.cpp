#include "UI/StreetLifeCharacterCreationWidget.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/EditableTextBox.h"
#include "Kismet/GameplayStatics.h"
#include "StreetLifeGameInstance.h"

void UStreetLifeCharacterCreationWidget::NativeConstruct()
{
	Super::NativeConstruct();

	if (Btn_GenderMale) Btn_GenderMale->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleGenderMaleClicked);
	if (Btn_GenderFemale) Btn_GenderFemale->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleGenderFemaleClicked);

	if (Btn_SkinPrev) Btn_SkinPrev->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleSkinPrevClicked);
	if (Btn_SkinNext) Btn_SkinNext->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleSkinNextClicked);

	if (Btn_HairPrev) Btn_HairPrev->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleHairPrevClicked);
	if (Btn_HairNext) Btn_HairNext->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleHairNextClicked);

	if (Btn_TopPrev) Btn_TopPrev->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleTopPrevClicked);
	if (Btn_TopNext) Btn_TopNext->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleTopNextClicked);

	if (Btn_BottomPrev) Btn_BottomPrev->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleBottomPrevClicked);
	if (Btn_BottomNext) Btn_BottomNext->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleBottomNextClicked);

	if (Btn_ShoesPrev) Btn_ShoesPrev->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleShoesPrevClicked);
	if (Btn_ShoesNext) Btn_ShoesNext->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::HandleShoesNextClicked);

	if (Btn_Confirm) Btn_Confirm->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::ConfirmAndStartGame);
	if (Btn_Back) Btn_Back->OnClicked.AddDynamic(this, &UStreetLifeCharacterCreationWidget::CancelCreation);

	if (Input_CharacterName)
	{
		Input_CharacterName->SetText(FText::FromString(CurrentAppearance.CharacterName));
	}

	RefreshLabels();
}

void UStreetLifeCharacterCreationWidget::HandleGenderMaleClicked() { SetGender(0); }
void UStreetLifeCharacterCreationWidget::HandleGenderFemaleClicked() { SetGender(1); }
void UStreetLifeCharacterCreationWidget::HandleSkinPrevClicked() { CycleSkinTone(-1); }
void UStreetLifeCharacterCreationWidget::HandleSkinNextClicked() { CycleSkinTone(1); }
void UStreetLifeCharacterCreationWidget::HandleHairPrevClicked() { CycleHairStyle(-1); }
void UStreetLifeCharacterCreationWidget::HandleHairNextClicked() { CycleHairStyle(1); }
void UStreetLifeCharacterCreationWidget::HandleTopPrevClicked() { CycleTopClothing(-1); }
void UStreetLifeCharacterCreationWidget::HandleTopNextClicked() { CycleTopClothing(1); }
void UStreetLifeCharacterCreationWidget::HandleBottomPrevClicked() { CycleBottomClothing(-1); }
void UStreetLifeCharacterCreationWidget::HandleBottomNextClicked() { CycleBottomClothing(1); }
void UStreetLifeCharacterCreationWidget::HandleShoesPrevClicked() { CycleShoes(-1); }
void UStreetLifeCharacterCreationWidget::HandleShoesNextClicked() { CycleShoes(1); }

void UStreetLifeCharacterCreationWidget::SetGender(int32 GenderIndex)
{
	CurrentAppearance.GenderIndex = FMath::Clamp(GenderIndex, 0, 1);
	RefreshLabels();
	OnCustomizationUpdated(CurrentAppearance);
}

void UStreetLifeCharacterCreationWidget::CycleSkinTone(int32 Direction)
{
	CurrentAppearance.SkinToneIndex = (CurrentAppearance.SkinToneIndex + Direction + NumSkinTones) % NumSkinTones;
	RefreshLabels();
	OnCustomizationUpdated(CurrentAppearance);
}

void UStreetLifeCharacterCreationWidget::CycleHairStyle(int32 Direction)
{
	CurrentAppearance.HairStyleIndex = (CurrentAppearance.HairStyleIndex + Direction + NumHairStyles) % NumHairStyles;
	RefreshLabels();
	OnCustomizationUpdated(CurrentAppearance);
}

void UStreetLifeCharacterCreationWidget::CycleTopClothing(int32 Direction)
{
	CurrentAppearance.TopClothingIndex = (CurrentAppearance.TopClothingIndex + Direction + NumTops) % NumTops;
	RefreshLabels();
	OnCustomizationUpdated(CurrentAppearance);
}

void UStreetLifeCharacterCreationWidget::CycleBottomClothing(int32 Direction)
{
	CurrentAppearance.BottomClothingIndex = (CurrentAppearance.BottomClothingIndex + Direction + NumBottoms) % NumBottoms;
	RefreshLabels();
	OnCustomizationUpdated(CurrentAppearance);
}

void UStreetLifeCharacterCreationWidget::CycleShoes(int32 Direction)
{
	CurrentAppearance.ShoesIndex = (CurrentAppearance.ShoesIndex + Direction + NumShoes) % NumShoes;
	RefreshLabels();
	OnCustomizationUpdated(CurrentAppearance);
}

void UStreetLifeCharacterCreationWidget::RefreshLabels()
{
	if (Text_SkinLabel)
	{
		Text_SkinLabel->SetText(FText::Format(FText::FromString(TEXT("Tone {0}/{1}")), FText::AsNumber(CurrentAppearance.SkinToneIndex + 1), FText::AsNumber(NumSkinTones)));
	}
	if (Text_HairLabel)
	{
		const TCHAR* HairStyles[] = { TEXT("Fresh Fade"), TEXT("Short Afro"), TEXT("Twists"), TEXT("Cornrows"), TEXT("Locs"), TEXT("Buzz Cut"), TEXT("Classic Part"), TEXT("Textured Crop") };
		Text_HairLabel->SetText(FText::FromString(HairStyles[CurrentAppearance.HairStyleIndex % 8]));
	}
	if (Text_TopLabel)
	{
		const TCHAR* Tops[] = { TEXT("Vintage Graphic Tee"), TEXT("Kente Accent Polo"), TEXT("Hoodie - Black"), TEXT("Linen Button-down"), TEXT("Sleeveless Vest"), TEXT("Street Track Jacket") };
		Text_TopLabel->SetText(FText::FromString(Tops[CurrentAppearance.TopClothingIndex % 6]));
	}
	if (Text_BottomLabel)
	{
		const TCHAR* Bottoms[] = { TEXT("Distressed Cargo Pants"), TEXT("Slim Black Denim"), TEXT("Relaxed Khaki Chinos"), TEXT("Track Pants"), TEXT("Utility Shorts") };
		Text_BottomLabel->SetText(FText::FromString(Bottoms[CurrentAppearance.BottomClothingIndex % 5]));
	}
	if (Text_ShoesLabel)
	{
		const TCHAR* Shoes[] = { TEXT("Classic Court Sneakers"), TEXT("High-Top Retro"), TEXT("Slip-On Loafers"), TEXT("Urban Boots") };
		Text_ShoesLabel->SetText(FText::FromString(Shoes[CurrentAppearance.ShoesIndex % 4]));
	}
}

void UStreetLifeCharacterCreationWidget::ConfirmAndStartGame()
{
	if (Input_CharacterName)
	{
		FString EnteredName = Input_CharacterName->GetText().ToString().TrimStartAndEnd();
		if (EnteredName.IsEmpty())
		{
			if (Text_ValidationError)
			{
				Text_ValidationError->SetText(FText::FromString(TEXT("Please enter a character name to begin your journey.")));
				Text_ValidationError->SetVisibility(ESlateVisibility::Visible);
			}
			return;
		}
		CurrentAppearance.CharacterName = EnteredName;
	}

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		GI->CharacterAppearance = CurrentAppearance;
		GI->SaveGameData(TEXT("StreetLifeSave_01"));
	}

	OnCreationConfirmed.Broadcast();

	// Load Game Level
	UGameplayStatics::OpenLevel(GetWorld(), FName(TEXT("MAP_AccraCity_Central")));
}

void UStreetLifeCharacterCreationWidget::CancelCreation()
{
	OnCreationCancelled.Broadcast();
	RemoveFromParent();
}
