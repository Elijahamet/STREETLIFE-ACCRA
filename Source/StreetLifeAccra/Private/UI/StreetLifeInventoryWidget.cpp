#include "UI/StreetLifeInventoryWidget.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/ScrollBox.h"
#include "StreetLifeGameInstance.h"
#include "StreetLifePlayerController.h"

void UStreetLifeInventoryWidget::NativeConstruct()
{
	Super::NativeConstruct();

	ActiveCategoryIndex = 0;

	if (Tab_Personal) Tab_Personal->OnClicked.AddDynamic(this, &UStreetLifeInventoryWidget::HandleTabPersonalClicked);
	if (Tab_Consumables) Tab_Consumables->OnClicked.AddDynamic(this, &UStreetLifeInventoryWidget::HandleTabConsumablesClicked);
	if (Tab_Tools) Tab_Tools->OnClicked.AddDynamic(this, &UStreetLifeInventoryWidget::HandleTabToolsClicked);
	if (Tab_Documents) Tab_Documents->OnClicked.AddDynamic(this, &UStreetLifeInventoryWidget::HandleTabDocumentsClicked);
	if (Tab_Misc) Tab_Misc->OnClicked.AddDynamic(this, &UStreetLifeInventoryWidget::HandleTabMiscClicked);

	if (Btn_UseItem) Btn_UseItem->OnClicked.AddDynamic(this, &UStreetLifeInventoryWidget::UseSelectedItem);
	if (Btn_DropItem) Btn_DropItem->OnClicked.AddDynamic(this, &UStreetLifeInventoryWidget::DropSelectedItem);
	if (Btn_Close) Btn_Close->OnClicked.AddDynamic(this, &UStreetLifeInventoryWidget::CloseInventory);

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && Text_WalletBalance)
	{
		FString BalanceStr = FString::Printf(TEXT("CASH: GH₵ %s"), *FText::AsNumber(GI->GetPlayerMoney()).ToString());
		Text_WalletBalance->SetText(FText::FromString(BalanceStr));
	}

	PopulateItems();
}

void UStreetLifeInventoryWidget::HandleTabPersonalClicked() { FilterCategory(0); }
void UStreetLifeInventoryWidget::HandleTabConsumablesClicked() { FilterCategory(1); }
void UStreetLifeInventoryWidget::HandleTabToolsClicked() { FilterCategory(2); }
void UStreetLifeInventoryWidget::HandleTabDocumentsClicked() { FilterCategory(3); }
void UStreetLifeInventoryWidget::HandleTabMiscClicked() { FilterCategory(4); }

void UStreetLifeInventoryWidget::FilterCategory(int32 CategoryIndex)
{
	ActiveCategoryIndex = CategoryIndex;
	PopulateItems();
}

void UStreetLifeInventoryWidget::PopulateItems()
{
	if (!ItemGridScroll) return;
	ItemGridScroll->ClearChildren();

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (!GI) return;

	TArray<FStreetLifeInventoryItem> Items = GI->GetInventory();
	bool bFoundSelected = false;

	for (const FStreetLifeInventoryItem& Item : Items)
	{
		// Match category (0=All/Personal, 1=Consumable, 2=Tool, 3=Document, 4=Misc)
		if (ActiveCategoryIndex == 1 && Item.Category != EStreetLifeItemCategory::Consumable) continue;
		if (ActiveCategoryIndex == 2 && Item.Category != EStreetLifeItemCategory::Tool) continue;
		if (ActiveCategoryIndex == 3 && Item.Category != EStreetLifeItemCategory::Document) continue;
		if (ActiveCategoryIndex == 4 && Item.Category != EStreetLifeItemCategory::Miscellaneous) continue;

		if (!bFoundSelected)
		{
			SelectedItemID = Item.ItemID;
			DisplayItemDetails(Item);
			bFoundSelected = true;
		}

		UButton* ItemButton = NewObject<UButton>(this);
		UTextBlock* ItemLabel = NewObject<UTextBlock>(this);
		ItemLabel->SetText(FText::Format(FText::FromString(TEXT("[x{0}] {1}")), FText::AsNumber(Item.Quantity), Item.ItemName));
		ItemButton->AddChild(ItemLabel);
		ItemGridScroll->AddChild(ItemButton);
	}
}

void UStreetLifeInventoryWidget::SelectItem(FName ItemID)
{
	SelectedItemID = ItemID;
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		for (const FStreetLifeInventoryItem& Item : GI->GetInventory())
		{
			if (Item.ItemID == ItemID)
			{
				DisplayItemDetails(Item);
				break;
			}
		}
	}
}

void UStreetLifeInventoryWidget::DisplayItemDetails(const FStreetLifeInventoryItem& Item)
{
	if (Text_ItemName) Text_ItemName->SetText(Item.ItemName);
	if (Text_ItemCategory)
	{
		const UEnum* EnumPtr = StaticEnum<EStreetLifeItemCategory>();
		Text_ItemCategory->SetText(EnumPtr ? EnumPtr->GetDisplayNameTextByValue((int64)Item.Category) : FText::FromString(TEXT("Item")));
	}
	if (Text_ItemDescription) Text_ItemDescription->SetText(Item.Description);
	if (Text_ItemStats)
	{
		FString StatsStr = FString::Printf(TEXT("QTY: %d  |  WT: %.2f kg  |  VALUE: GH₵ %d"), Item.Quantity, Item.WeightKg, Item.ValueGHS);
		Text_ItemStats->SetText(FText::FromString(StatsStr));
	}
	if (Btn_UseItem)
	{
		Btn_UseItem->SetIsEnabled(Item.bIsUsable);
	}
}

void UStreetLifeInventoryWidget::UseSelectedItem()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && SelectedItemID != NAME_None)
	{
		// If Pure Water, restore stamina via PlayerController
		if (SelectedItemID == TEXT("ITEM_PureWater"))
		{
			AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
			if (PC)
			{
				PC->UpdatePlayerStats(1.0f, 1.0f);
			}
			GI->RemoveInventoryItem(SelectedItemID, 1);
			PopulateItems();
		}
	}
}

void UStreetLifeInventoryWidget::DropSelectedItem()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && SelectedItemID != NAME_None)
	{
		GI->RemoveInventoryItem(SelectedItemID, 1);
		PopulateItems();
	}
}

void UStreetLifeInventoryWidget::CloseInventory()
{
	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
	if (PC)
	{
		PC->ToggleInventory();
	}
	else
	{
		RemoveFromParent();
	}
}
