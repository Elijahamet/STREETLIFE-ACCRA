#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Gameplay/StreetLifeInteractableInterface.h"
#include "StreetLifeInteractableProp.generated.h"

class UStaticMeshComponent;
class AStreetLifePlayerController;

UENUM(BlueprintType)
enum class EStreetLifePropKind : uint8
{
	NPCStallkeeper    UMETA(DisplayName = "NPC Stallkeeper"),
	CollectibleParcel UMETA(DisplayName = "Collectible Parcel"),
	ShopDoor          UMETA(DisplayName = "Openable Door"),
	StreetBench       UMETA(DisplayName = "Rest Bench")
};

UCLASS()
class STREETLIFEACCRA_API AStreetLifeInteractableProp : public AActor, public IStreetLifeInteractableInterface
{
	GENERATED_BODY()

public:
	AStreetLifeInteractableProp();

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Interaction")
	void ConfigureProp(EStreetLifePropKind InKind, const FText& InPromptText, const FVector& InMeshScale);

	// IStreetLifeInteractableInterface
	virtual FText GetInteractionPromptText_Implementation() const override;
	virtual FString GetInteractionKeyLabel_Implementation() const override;
	virtual bool CanInteract_Implementation(AActor* Interactor) const override;
	virtual void OnInteract_Implementation(AActor* Interactor, AStreetLifePlayerController* PlayerController) override;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> PropMesh;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "StreetLife|Interaction")
	EStreetLifePropKind PropKind;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "StreetLife|Interaction")
	FText PromptText;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "StreetLife|Interaction")
	FString KeyLabel;

private:
	bool bHasBeenUsed;
	bool bDoorIsOpen;
};
