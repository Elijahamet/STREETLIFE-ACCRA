#include "StreetLifeSaveGame.h"

UStreetLifeSaveGame::UStreetLifeSaveGame()
{
	SlotName = TEXT("StreetLifeSave_01");
	UserIndex = 0;
	SaveTimestamp = FDateTime::Now();
	TotalPlayTimeSeconds = 0.0f;

	PlayerName = FText::FromString(TEXT("Kojo Mensah"));
	MoneyGHS = 250;
	CurrentDistrict = FText::FromString(TEXT("Jamestown - Light House Pier"));
	ActiveMissionID = TEXT("MIS_FirstDelivery");
}
