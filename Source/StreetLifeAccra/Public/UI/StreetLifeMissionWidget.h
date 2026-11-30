#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeMissionWidget.generated.h"

class UButton;
class UTextBlock;
class UScrollBox;
class UVerticalBox;

UCLASS()
class STREETLIFEACCRA_API UStreetLifeMissionWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;

	UFUNCTION(BlueprintCallable, Category = "Missions")
	void FilterMissions(int32 CategoryIndex); // 0=All, 1=Main, 2=Side, 3=Completed

	UFUNCTION(BlueprintCallable, Category = "Missions")
	void SelectMission(FName MissionID);

	UFUNCTION(BlueprintCallable, Category = "Missions")
	void TrackSelectedMission();

	UFUNCTION(BlueprintCallable, Category = "Missions")
	void CloseMissions();

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_All;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Main;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Side;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Tab_Completed;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UScrollBox> MissionListScroll;

	// Details Panel
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_DetailTitle;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_DetailDistrict;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_DetailDescription;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_DetailReward;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UVerticalBox> ObjectivesContainer;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_TrackMission;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_TrackButtonLabel;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Close;

	FName SelectedMissionID;
	int32 CurrentFilterCategory;

	UFUNCTION() void HandleTabAllClicked();
	UFUNCTION() void HandleTabMainClicked();
	UFUNCTION() void HandleTabSideClicked();
	UFUNCTION() void HandleTabCompletedClicked();

	void PopulateMissionList();
	void DisplayMissionDetails(const FStreetLifeMissionData& Mission);
};
