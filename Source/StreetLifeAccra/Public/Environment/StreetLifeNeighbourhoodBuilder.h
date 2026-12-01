#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StreetLifeNeighbourhoodBuilder.generated.h"

class UStaticMeshComponent;
class UStaticMesh;
class UMaterialInstanceDynamic;

UCLASS()
class STREETLIFEACCRA_API AStreetLifeNeighbourhoodBuilder : public AActor
{
	GENERATED_BODY()

public:
	AStreetLifeNeighbourhoodBuilder();

	virtual void BeginPlay() override;

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Environment")
	void BuildOsuNeighbourhood();

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Environment")
	TObjectPtr<USceneComponent> NeighbourhoodRoot;

	UPROPERTY(EditDefaultsOnly, Category = "Environment|Meshes")
	TObjectPtr<UStaticMesh> CubeMeshAsset;

	UPROPERTY(EditDefaultsOnly, Category = "Environment|Meshes")
	TObjectPtr<UStaticMesh> CylinderMeshAsset;

	UPROPERTY(EditDefaultsOnly, Category = "Environment|Meshes")
	TObjectPtr<UStaticMesh> SphereMeshAsset;

private:
	TArray<TObjectPtr<UStaticMeshComponent>> SpawnedMeshParts;
	bool bHasBuilt;

	UStaticMeshComponent* SpawnBlock(const FVector& Location, const FVector& Scale, const FRotator& Rotation, const FLinearColor& TintColor, bool bUseCylinder = false, bool bUseSphere = false);
	void BuildRoadsAndDrainage();
	void BuildCompoundHouse(const FVector& Origin);
	void BuildApartmentBlock(const FVector& Origin);
	void BuildRoadsideShops(const FVector& Origin);
	void BuildStreetFurnitureAndTrees();
	void SpawnParkedVehiclesAndInteractables();
};
