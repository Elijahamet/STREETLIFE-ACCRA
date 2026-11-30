#include "UI/StreetLifeMissionWidget.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/ScrollBox.h"
#include "Components/VerticalBox.h"
#include "StreetLifeGameInstance.h"
#include "StreetLifePlayerController.h"

void UStreetLifeMissionWidget::NativeConstruct()
{
	Super::NativeConstruct();

	CurrentFilterCategory = 0;

	if (Tab_All) Tab_All->OnClicked.AddDynamic(this, &UStreetLifeMissionWidget::HandleTabAllClicked);
	if (Tab_Main) Tab_Main->OnClicked.AddDynamic(this, &UStreetLifeMissionWidget::HandleTabMainClicked);
	if (Tab_Side) Tab_Side->OnClicked.AddDynamic(this, &UStreetLifeMissionWidget::HandleTabSideClicked);
	if (Tab_Completed) Tab_Completed->OnClicked.AddDynamic(this, &UStreetLifeMissionWidget::HandleTabCompletedClicked);

	if (Btn_TrackMission) Btn_TrackMission->OnClicked.AddDynamic(this, &UStreetLifeMissionWidget::TrackSelectedMission);
	if (Btn_Close) Btn_Close->OnClicked.AddDynamic(this, &UStreetLifeMissionWidget::CloseMissions);

	PopulateMissionList();
}

void UStreetLifeMissionWidget::HandleTabAllClicked() { FilterMissions(0); }
void UStreetLifeMissionWidget::HandleTabMainClicked() { FilterMissions(1); }
void UStreetLifeMissionWidget::HandleTabSideClicked() { FilterMissions(2); }
void UStreetLifeMissionWidget::HandleTabCompletedClicked() { FilterMissions(3); }

void UStreetLifeMissionWidget::FilterMissions(int32 CategoryIndex)
{
	CurrentFilterCategory = CategoryIndex;
	PopulateMissionList();
}

void UStreetLifeMissionWidget::PopulateMissionList()
{
	if (!MissionListScroll) return;
	MissionListScroll->ClearChildren();

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (!GI) return;

	TArray<FStreetLifeMissionData> Missions = GI->GetAllMissions();
	bool bFoundSelected = false;

	for (const FStreetLifeMissionData& Mission : Missions)
	{
		// Filtering
		if (CurrentFilterCategory == 1 && Mission.Type != EStreetLifeMissionType::MainStory) continue;
		if (CurrentFilterCategory == 2 && Mission.Type != EStreetLifeMissionType::SideJob && Mission.Type != EStreetLifeMissionType::Delivery) continue;
		if (CurrentFilterCategory == 3 && Mission.State != EStreetLifeMissionState::Completed) continue;

		if (!bFoundSelected)
		{
			SelectedMissionID = Mission.MissionID;
			DisplayMissionDetails(Mission);
			bFoundSelected = true;
		}

		UButton* MissionBtn = NewObject<UButton>(this);
		UTextBlock* MissionLabel = NewObject<UTextBlock>(this);
		MissionLabel->SetText(FText::Format(FText::FromString(TEXT("• {0}")), Mission.Title));
		MissionBtn->AddChild(MissionLabel);
		MissionListScroll->AddChild(MissionBtn);
	}
}

void UStreetLifeMissionWidget::SelectMission(FName MissionID)
{
	SelectedMissionID = MissionID;
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		for (const FStreetLifeMissionData& Mission : GI->GetAllMissions())
		{
			if (Mission.MissionID == MissionID)
			{
				DisplayMissionDetails(Mission);
				break;
			}
		}
	}
}

void UStreetLifeMissionWidget::DisplayMissionDetails(const FStreetLifeMissionData& Mission)
{
	if (Text_DetailTitle) Text_DetailTitle->SetText(Mission.Title);
	if (Text_DetailDistrict) Text_DetailDistrict->SetText(Mission.DistrictName);
	if (Text_DetailDescription) Text_DetailDescription->SetText(Mission.Description);
	if (Text_DetailReward)
	{
		FString RewardStr = FString::Printf(TEXT("REWARD: GH₵ %d  (+%d REP)"), Mission.RewardGHS, Mission.RewardReputation);
		Text_DetailReward->SetText(FText::FromString(RewardStr));
	}

	if (ObjectivesContainer)
	{
		ObjectivesContainer->ClearChildren();
		for (const FStreetLifeMissionObjective& Obj : Mission.Objectives)
		{
			UTextBlock* ObjText = NewObject<UTextBlock>(this);
			FString StatusMark = Obj.bIsCompleted ? TEXT("[✓] ") : TEXT("[ ] ");
			ObjText->SetText(FText::FromString(StatusMark + Obj.Description.ToString()));
			ObjectivesContainer->AddChild(ObjText);
		}
	}
}

void UStreetLifeMissionWidget::TrackSelectedMission()
{
	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && SelectedMissionID != NAME_None)
	{
		GI->SetActiveMission(SelectedMissionID);
	}
}

void UStreetLifeMissionWidget::CloseMissions()
{
	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
	if (PC)
	{
		PC->ToggleMissions();
	}
	else
	{
		RemoveFromParent();
	}
}
