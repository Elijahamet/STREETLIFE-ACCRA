#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeCharacterCreationWidget.generated.h"

class UButton;
class UTextBlock;
class UEditableTextBox;
class UImage;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnCharacterCreationFinishedSignature);

UCLASS()
class STREETLIFEACCRA_API UStreetLifeCharacterCreationWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;

	UPROPERTY(BlueprintAssignable, Category = "Customization|Events")
	FOnCharacterCreationFinishedSignature OnCreationCancelled;

	UPROPERTY(BlueprintAssignable, Category = "Customization|Events")
	FOnCharacterCreationFinishedSignature OnCreationConfirmed;

	// Customization Modifiers
	UFUNCTION(BlueprintCallable, Category = "Customization")
	void SetGender(int32 GenderIndex);

	UFUNCTION(BlueprintCallable, Category = "Customization")
	void CycleSkinTone(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Customization")
	void CycleHairStyle(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Customization")
	void CycleTopClothing(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Customization")
	void CycleBottomClothing(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Customization")
	void CycleShoes(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Customization")
	void ConfirmAndStartGame();

	UFUNCTION(BlueprintCallable, Category = "Customization")
	void CancelCreation();

	// Blueprint hook for 3D Preview Character mesh update
	UFUNCTION(BlueprintImplementableEvent, Category = "Customization|Preview")
	void OnCustomizationUpdated(const FStreetLifeCharacterCustomization& UpdatedAppearance);

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UEditableTextBox> Input_CharacterName;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_GenderMale;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_GenderFemale;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_SkinPrev;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_SkinNext;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_SkinLabel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_HairPrev;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_HairNext;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_HairLabel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_TopPrev;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_TopNext;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_TopLabel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_BottomPrev;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_BottomNext;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_BottomLabel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_ShoesPrev;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_ShoesNext;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_ShoesLabel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Confirm;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Back;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_ValidationError;

	UPROPERTY(BlueprintReadOnly, Category = "Customization")
	FStreetLifeCharacterCustomization CurrentAppearance;

	// Internal zero-parameter button handlers for UButton::OnClicked delegate
	UFUNCTION() void HandleGenderMaleClicked();
	UFUNCTION() void HandleGenderFemaleClicked();
	UFUNCTION() void HandleSkinPrevClicked();
	UFUNCTION() void HandleSkinNextClicked();
	UFUNCTION() void HandleHairPrevClicked();
	UFUNCTION() void HandleHairNextClicked();
	UFUNCTION() void HandleTopPrevClicked();
	UFUNCTION() void HandleTopNextClicked();
	UFUNCTION() void HandleBottomPrevClicked();
	UFUNCTION() void HandleBottomNextClicked();
	UFUNCTION() void HandleShoesPrevClicked();
	UFUNCTION() void HandleShoesNextClicked();

	// Asset Option Counts
	const int32 NumSkinTones = 6;
	const int32 NumHairStyles = 8;
	const int32 NumTops = 6;
	const int32 NumBottoms = 5;
	const int32 NumShoes = 4;

	void RefreshLabels();
};
