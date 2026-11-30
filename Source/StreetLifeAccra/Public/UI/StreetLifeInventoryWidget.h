#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeInventoryWidget.generated.h"

class UButton;
class UTextBlock;
class UScrollBox;
class UWrapBox;
class UImage;

UCLASS()
class STREETLIFEACCRA_API UStreetLifeInventoryWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;

	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void FilterCategory(int32 CategoryIndex);

	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void SelectItem(FName ItemID);

	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void UseSelectedItem();

	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void DropSelectedItem();

	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void CloseInventory();

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Personal;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Consumables;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Tools;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Documents;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Misc;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UScrollBox> ItemGridScroll;

	// Details Pane
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_ItemName;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_ItemCategory;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_ItemDescription;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_ItemStats;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_UseItem;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_UseButtonLabel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_DropItem;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Close;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_WalletBalance;

	FName SelectedItemID;
	int32 ActiveCategoryIndex;

	UFUNCTION() void HandleTabPersonalClicked();
	UFUNCTION() void HandleTabConsumablesClicked();
	UFUNCTION() void HandleTabToolsClicked();
	UFUNCTION() void HandleTabDocumentsClicked();
	UFUNCTION() void HandleTabMiscClicked();

	void PopulateItems();
	void DisplayItemDetails(const FStreetLifeInventoryItem& Item);
};
