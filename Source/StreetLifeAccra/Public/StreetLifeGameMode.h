#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "StreetLifeGameMode.generated.h"

UCLASS()
class STREETLIFEACCRA_API AStreetLifeGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AStreetLifeGameMode();

	virtual void BeginPlay() override;
};
