#include "StreetLifeGameMode.h"
#include "StreetLifePlayerController.h"
#include "Gameplay/StreetLifeCharacter.h"

AStreetLifeGameMode::AStreetLifeGameMode()
{
	PlayerControllerClass = AStreetLifePlayerController::StaticClass();
	DefaultPawnClass = AStreetLifeCharacter::StaticClass();
}

void AStreetLifeGameMode::BeginPlay()
{
	Super::BeginPlay();
}
