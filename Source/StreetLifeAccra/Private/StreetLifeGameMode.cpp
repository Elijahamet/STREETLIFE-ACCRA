#include "StreetLifeGameMode.h"
#include "StreetLifePlayerController.h"
#include "Gameplay/StreetLifeCharacter.h"
#include "Gameplay/StreetLifeWorldAtmosphere.h"
#include "Environment/StreetLifeNeighbourhoodBuilder.h"
#include "Engine/World.h"

AStreetLifeGameMode::AStreetLifeGameMode()
{
	PlayerControllerClass = AStreetLifePlayerController::StaticClass();
	DefaultPawnClass = AStreetLifeCharacter::StaticClass();
}

void AStreetLifeGameMode::BeginPlay()
{
	Super::BeginPlay();

	UWorld* World = GetWorld();
	if (World)
	{
		World->SpawnActor<AStreetLifeNeighbourhoodBuilder>();
		World->SpawnActor<AStreetLifeWorldAtmosphere>();
	}
}
