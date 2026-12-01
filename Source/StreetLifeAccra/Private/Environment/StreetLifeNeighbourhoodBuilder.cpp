#include "Environment/StreetLifeNeighbourhoodBuilder.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"
#include "Gameplay/StreetLifeInteractableProp.h"
#include "Gameplay/StreetLifeVehiclePawn.h"

AStreetLifeNeighbourhoodBuilder::AStreetLifeNeighbourhoodBuilder()
{
	PrimaryActorTick.bCanEverTick = false;

	NeighbourhoodRoot = CreateDefaultSubobject<USceneComponent>(TEXT("NeighbourhoodRoot"));
	if (NeighbourhoodRoot)
	{
		RootComponent = NeighbourhoodRoot;
	}

	bHasBuilt = false;

	// Resolve standard UE5 engine primitives safely when running inside Unreal Engine
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		CubeMeshAsset = CubeFinder.Object;
	}
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylFinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (CylFinder.Succeeded())
	{
		CylinderMeshAsset = CylFinder.Object;
	}
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphFinder(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	if (SphFinder.Succeeded())
	{
		SphereMeshAsset = SphFinder.Object;
	}
}

void AStreetLifeNeighbourhoodBuilder::BeginPlay()
{
	Super::BeginPlay();
	if (!bHasBuilt)
	{
		BuildOsuNeighbourhood();
	}
}

UStaticMeshComponent* AStreetLifeNeighbourhoodBuilder::SpawnBlock(const FVector& Location, const FVector& Scale, const FRotator& Rotation, const FLinearColor& TintColor, bool bUseCylinder, bool bUseSphere)
{
	UStaticMeshComponent* Comp = NewObject<UStaticMeshComponent>(this);
	if (!Comp)
	{
		return nullptr;
	}

	UStaticMesh* TargetMesh = bUseSphere ? SphereMeshAsset : (bUseCylinder ? CylinderMeshAsset : CubeMeshAsset);
	if (TargetMesh)
	{
		Comp->SetStaticMesh(TargetMesh);
	}

	Comp->SetRelativeLocation(Location);
	Comp->SetRelativeRotation(Rotation);
	Comp->SetRelativeScale3D(Scale);
	Comp->SetCollisionProfileName(TEXT("BlockAll"));

	if (NeighbourhoodRoot)
	{
		Comp->SetupAttachment(NeighbourhoodRoot);
	}
	Comp->RegisterComponent();

	UMaterialInstanceDynamic* DynMat = Comp->CreateAndSetMaterialInstanceDynamic(0);
	if (DynMat)
	{
		DynMat->SetVectorParameterValue(TEXT("Color"), TintColor);
		DynMat->SetVectorParameterValue(TEXT("BaseColor"), TintColor);
	}

	SpawnedMeshParts.Add(Comp);
	return Comp;
}

void AStreetLifeNeighbourhoodBuilder::BuildOsuNeighbourhood()
{
	if (bHasBuilt)
	{
		return;
	}
	bHasBuilt = true;

	BuildRoadsAndDrainage();
	BuildCompoundHouse(FVector(-1600.0f, -1400.0f, 0.0f));
	BuildApartmentBlock(FVector(1650.0f, -1550.0f, 0.0f));
	BuildRoadsideShops(FVector(-1450.0f, 1300.0f, 0.0f));
	BuildStreetFurnitureAndTrees();
	SpawnParkedVehiclesAndInteractables();
}

void AStreetLifeNeighbourhoodBuilder::BuildRoadsAndDrainage()
{
	const FLinearColor LateriteEarth(0.32f, 0.16f, 0.09f, 1.0f);
	const FLinearColor Asphalt(0.06f, 0.065f, 0.075f, 1.0f);
	const FLinearColor ConcreteSidewalk(0.36f, 0.34f, 0.32f, 1.0f);
	const FLinearColor DrainDark(0.11f, 0.11f, 0.12f, 1.0f);
	const FLinearColor RoadGoldLine(0.83f, 0.63f, 0.25f, 1.0f);
	const FLinearColor CrosswalkWhite(0.86f, 0.84f, 0.80f, 1.0f);

	// Ground base earth apron
	SpawnBlock(FVector(0.0f, 0.0f, -25.0f), FVector(120.0f, 120.0f, 0.5f), FRotator(0, 0, 0), LateriteEarth);

	// Main North-South Asphalt Road (Oxford Street Spur) & East-West Junction
	SpawnBlock(FVector(0.0f, 0.0f, 0.0f), FVector(9.0f, 96.0f, 0.14f), FRotator(0, 0, 0), Asphalt);
	SpawnBlock(FVector(0.0f, 0.0f, 0.5f), FVector(96.0f, 8.5f, 0.14f), FRotator(0, 0, 0), Asphalt);

	// Raised Concrete Sidewalks & Drainage Gutters around all 4 city quadrants
	SpawnBlock(FVector(-1850.0f, -1850.0f, 10.0f), FVector(26.0f, 26.0f, 0.22f), FRotator(0, 0, 0), ConcreteSidewalk);
	SpawnBlock(FVector(1850.0f, -1850.0f, 10.0f), FVector(26.0f, 26.0f, 0.22f), FRotator(0, 0, 0), ConcreteSidewalk);
	SpawnBlock(FVector(-1850.0f, 1850.0f, 10.0f), FVector(26.0f, 26.0f, 0.22f), FRotator(0, 0, 0), ConcreteSidewalk);
	SpawnBlock(FVector(1850.0f, 1850.0f, 10.0f), FVector(26.0f, 26.0f, 0.22f), FRotator(0, 0, 0), ConcreteSidewalk);

	// Roadside Storm Drainage Curbs
	SpawnBlock(FVector(-510.0f, -1850.0f, 3.0f), FVector(0.6f, 26.0f, 0.12f), FRotator(0, 0, 0), DrainDark);
	SpawnBlock(FVector(510.0f, -1850.0f, 3.0f), FVector(0.6f, 26.0f, 0.12f), FRotator(0, 0, 0), DrainDark);
	SpawnBlock(FVector(-510.0f, 1850.0f, 3.0f), FVector(0.6f, 26.0f, 0.12f), FRotator(0, 0, 0), DrainDark);
	SpawnBlock(FVector(510.0f, 1850.0f, 3.0f), FVector(0.6f, 26.0f, 0.12f), FRotator(0, 0, 0), DrainDark);

	// Dashed Yellow Road Center Markings
	for (int32 i = -10; i <= 10; ++i)
	{
		if (i >= -1 && i <= 1) continue; // skip junction
		SpawnBlock(FVector(0.0f, (float)(i * 380), 8.0f), FVector(0.18f, 1.8f, 0.02f), FRotator(0, 0, 0), RoadGoldLine);
	}

	// Pedestrian Crosswalk Stripes
	for (int32 s = -3; s <= 3; ++s)
	{
		SpawnBlock(FVector((float)(s * 110), 540.0f, 8.2f), FVector(0.45f, 2.4f, 0.02f), FRotator(0, 0, 0), CrosswalkWhite);
		SpawnBlock(FVector((float)(s * 110), -540.0f, 8.2f), FVector(0.45f, 2.4f, 0.02f), FRotator(0, 0, 0), CrosswalkWhite);
	}
}

void AStreetLifeNeighbourhoodBuilder::BuildCompoundHouse(const FVector& Origin)
{
	const FLinearColor CreamStucco(0.84f, 0.78f, 0.66f, 1.0f);
	const FLinearColor OchreTrim(0.68f, 0.42f, 0.18f, 1.0f);
	const FLinearColor ZincRoof(0.32f, 0.20f, 0.15f, 1.0f);

	// Perimeter Compound Courtyard Walls (with gateway facing East toward main street)
	SpawnBlock(Origin + FVector(0.0f, -520.0f, 130.0f), FVector(11.0f, 0.35f, 2.4f), FRotator(0, 0, 0), CreamStucco);
	SpawnBlock(Origin + FVector(0.0f, 520.0f, 130.0f), FVector(11.0f, 0.35f, 2.4f), FRotator(0, 0, 0), CreamStucco);
	SpawnBlock(Origin + FVector(-540.0f, 0.0f, 130.0f), FVector(0.35f, 10.6f, 2.4f), FRotator(0, 0, 0), CreamStucco);

	// Main Living Wing & Side Wing inside Courtyard
	SpawnBlock(Origin + FVector(-260.0f, -150.0f, 190.0f), FVector(4.2f, 6.4f, 3.6f), FRotator(0, 0, 0), CreamStucco);
	SpawnBlock(Origin + FVector(-260.0f, -150.0f, 385.0f), FVector(4.6f, 6.8f, 0.35f), FRotator(0, 0, 0), ZincRoof);
	SpawnBlock(Origin + FVector(120.0f, 280.0f, 170.0f), FVector(5.0f, 3.4f, 3.2f), FRotator(0, 0, 0), OchreTrim);
	SpawnBlock(Origin + FVector(120.0f, 280.0f, 345.0f), FVector(5.4f, 3.8f, 0.32f), FRotator(0, 0, 0), ZincRoof);
}

void AStreetLifeNeighbourhoodBuilder::BuildApartmentBlock(const FVector& Origin)
{
	const FLinearColor WarmTerracotta(0.64f, 0.34f, 0.22f, 1.0f);
	const FLinearColor BalconySlab(0.45f, 0.44f, 0.42f, 1.0f);
	const FLinearColor DarkWindow(0.06f, 0.08f, 0.11f, 1.0f);
	const FLinearColor PitchedRoof(0.24f, 0.15f, 0.12f, 1.0f);

	// Two-story Accra residential apartment structure
	SpawnBlock(Origin + FVector(0.0f, 0.0f, 360.0f), FVector(8.5f, 10.0f, 7.0f), FRotator(0, 0, 0), WarmTerracotta);
	// Second floor balcony overhang
	SpawnBlock(Origin + FVector(-460.0f, 0.0f, 370.0f), FVector(1.4f, 9.6f, 0.28f), FRotator(0, 0, 0), BalconySlab);
	// Roof cap
	SpawnBlock(Origin + FVector(0.0f, 0.0f, 735.0f), FVector(9.2f, 10.6f, 0.55f), FRotator(0, 0, 0), PitchedRoof);

	// Ground floor commercial bays + upper windows facing West road
	for (int32 w = -1; w <= 1; ++w)
	{
		SpawnBlock(Origin + FVector(-430.0f, (float)(w * 280), 520.0f), FVector(0.15f, 1.3f, 1.4f), FRotator(0, 0, 0), DarkWindow);
		SpawnBlock(Origin + FVector(-430.0f, (float)(w * 280), 180.0f), FVector(0.15f, 1.5f, 1.8f), FRotator(0, 0, 0), DarkWindow);
	}
}

void AStreetLifeNeighbourhoodBuilder::BuildRoadsideShops(const FVector& Origin)
{
	const FLinearColor ShopTeal(0.14f, 0.38f, 0.40f, 1.0f);
	const FLinearColor KioskGold(0.83f, 0.63f, 0.25f, 1.0f);
	const FLinearColor CanopyRed(0.68f, 0.22f, 0.18f, 1.0f);
	const FLinearColor CounterWood(0.38f, 0.24f, 0.14f, 1.0f);

	// Provisions Kiosk ("Auntie Efua Provisions")
	SpawnBlock(Origin + FVector(450.0f, -200.0f, 150.0f), FVector(3.4f, 4.2f, 2.8f), FRotator(0, 0, 0), ShopTeal);
	SpawnBlock(Origin + FVector(620.0f, -200.0f, 240.0f), FVector(1.6f, 4.4f, 0.14f), FRotator(12.0f, 0, 0), KioskGold);
	SpawnBlock(Origin + FVector(640.0f, -200.0f, 95.0f), FVector(0.7f, 3.6f, 0.9f), FRotator(0, 0, 0), CounterWood);

	// Roadside Market Stalls with Canopies
	for (int32 s = 0; s < 3; ++s)
	{
		const FVector StallPos = Origin + FVector(680.0f, (float)(220 + s * 320), 0.0f);
		SpawnBlock(StallPos + FVector(0, 0, 55.0f), FVector(1.4f, 2.2f, 0.85f), FRotator(0, 0, 0), CounterWood);
		SpawnBlock(StallPos + FVector(0, 0, 210.0f), FVector(1.8f, 2.5f, 0.12f), FRotator(8.0f, 0, 0), (s % 2 == 0) ? CanopyRed : KioskGold);
	}
}

void AStreetLifeNeighbourhoodBuilder::BuildStreetFurnitureAndTrees()
{
	const FLinearColor SteelPole(0.20f, 0.22f, 0.25f, 1.0f);
	const FLinearColor LampGlow(0.95f, 0.78f, 0.36f, 1.0f);
	const FLinearColor WoodPole(0.28f, 0.19f, 0.11f, 1.0f);
	const FLinearColor TrunkColor(0.26f, 0.18f, 0.11f, 1.0f);
	const FLinearColor CanopyGreen(0.14f, 0.34f, 0.16f, 1.0f);

	// Streetlights & Electricity Poles along both sides of the main avenue
	for (int32 i = -2; i <= 2; ++i)
	{
		if (i == 0) continue;
		const float YPos = (float)(i * 1150);

		// West Streetlight
		SpawnBlock(FVector(-620.0f, YPos, 280.0f), FVector(0.18f, 0.18f, 5.4f), FRotator(0, 0, 0), SteelPole, true, false);
		SpawnBlock(FVector(-560.0f, YPos, 540.0f), FVector(1.2f, 0.18f, 0.14f), FRotator(0, 0, 0), LampGlow);

		// East Timber Electricity Pole
		SpawnBlock(FVector(640.0f, YPos + 300.0f, 340.0f), FVector(0.22f, 0.22f, 6.6f), FRotator(0, 0, 0), WoodPole, true, false);
		SpawnBlock(FVector(640.0f, YPos + 300.0f, 620.0f), FVector(0.16f, 1.4f, 0.14f), FRotator(0, 0, 0), WoodPole);

		// Tropical Shade Trees
		const float SideX = (i % 2 == 0) ? -820.0f : 820.0f;
		SpawnBlock(FVector(SideX, YPos - 260.0f, 190.0f), FVector(0.38f, 0.38f, 3.6f), FRotator(0, 0, 0), TrunkColor, true, false);
		SpawnBlock(FVector(SideX, YPos - 260.0f, 430.0f), FVector(3.4f, 3.4f, 2.2f), FRotator(0, 0, 0), CanopyGreen, false, true);
	}
}

void AStreetLifeNeighbourhoodBuilder::SpawnParkedVehiclesAndInteractables()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	// Parked static vehicle body props along curb
	const FLinearColor SedanSilver(0.42f, 0.45f, 0.48f, 1.0f);
	SpawnBlock(FVector(310.0f, 1450.0f, 65.0f), FVector(1.9f, 4.1f, 1.1f), FRotator(0, 0, 0), SedanSilver);

	// 1. Interactable Auntie Efua Stallkeeper
	AStreetLifeInteractableProp* EfuaProp = World->SpawnActor<AStreetLifeInteractableProp>();
	if (EfuaProp)
	{
		EfuaProp->SetActorLocation(FVector(-760.0f, 1100.0f, 110.0f));
		EfuaProp->ConfigureProp(EStreetLifePropKind::NPCStallkeeper, FText::FromString(TEXT("TALK · AUNTIE EFUA")), FVector(0.65f, 0.65f, 1.75f));
	}

	// 2. Collectible Sealed Delivery Package
	AStreetLifeInteractableProp* ParcelProp = World->SpawnActor<AStreetLifeInteractableProp>();
	if (ParcelProp)
	{
		ParcelProp->SetActorLocation(FVector(-720.0f, 1280.0f, 105.0f));
		ParcelProp->ConfigureProp(EStreetLifePropKind::CollectibleParcel, FText::FromString(TEXT("COLLECT SEALED PACKAGE")), FVector(0.45f, 0.45f, 0.35f));
	}

	// 3. Rest Bench
	AStreetLifeInteractableProp* BenchProp = World->SpawnActor<AStreetLifeInteractableProp>();
	if (BenchProp)
	{
		BenchProp->SetActorLocation(FVector(-660.0f, -860.0f, 55.0f));
		BenchProp->ConfigureProp(EStreetLifePropKind::StreetBench, FText::FromString(TEXT("REST AT BENCH (+STAMINA)")), FVector(0.6f, 1.8f, 0.45f));
	}
}
