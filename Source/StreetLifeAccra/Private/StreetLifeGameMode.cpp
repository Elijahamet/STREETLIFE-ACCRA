#include "StreetLifeGameMode.h"
#include "StreetLifePlayerController.h"

AStreetLifeGameMode::AStreetLifeGameMode()
{
	PlayerControllerClass = AStreetLifePlayerController::StaticClass();
}

void AStreetLifeGameMode::BeginPlay()
{
	Super::BeginPlay();
}
