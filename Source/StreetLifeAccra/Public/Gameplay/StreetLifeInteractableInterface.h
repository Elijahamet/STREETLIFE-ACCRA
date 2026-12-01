#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "StreetLifeInteractableInterface.generated.h"

class AStreetLifePlayerController;

UINTERFACE(MinimalAPI, Blueprintable)
class UStreetLifeInteractableInterface : public UInterface
{
	GENERATED_BODY()
};

class STREETLIFEACCRA_API IStreetLifeInteractableInterface
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "StreetLife|Interaction")
	FText GetInteractionPromptText() const;

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "StreetLife|Interaction")
	FString GetInteractionKeyLabel() const;

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "StreetLife|Interaction")
	bool CanInteract(AActor* Interactor) const;

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "StreetLife|Interaction")
	void OnInteract(AActor* Interactor, AStreetLifePlayerController* PlayerController);
};
