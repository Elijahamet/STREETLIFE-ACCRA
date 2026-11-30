#include "UI/StreetLifeWorldMapWidget.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Components/Button.h"
#include "Input/Reply.h"
#include "StreetLifeGameInstance.h"
#include "StreetLifePlayerController.h"

void UStreetLifeWorldMapWidget::NativeConstruct()
{
	Super::NativeConstruct();

	CurrentZoomScale = 1.0f;
	MapPanOffset = FVector2D::ZeroVector;
	bIsDraggingMap = false;

	if (Btn_ZoomIn) Btn_ZoomIn->OnClicked.AddDynamic(this, &UStreetLifeWorldMapWidget::ZoomIn);
	if (Btn_ZoomOut) Btn_ZoomOut->OnClicked.AddDynamic(this, &UStreetLifeWorldMapWidget::ZoomOut);
	if (Btn_CenterPlayer) Btn_CenterPlayer->OnClicked.AddDynamic(this, &UStreetLifeWorldMapWidget::CenterOnPlayer);
	if (Btn_Close) Btn_Close->OnClicked.AddDynamic(this, &UStreetLifeWorldMapWidget::CloseMap);

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI && Text_CurrentDistrict)
	{
		Text_CurrentDistrict->SetText(GI->GetCurrentDistrict());
	}

	InitializeAccraMarkers();
	CenterOnPlayer();
}

void UStreetLifeWorldMapWidget::InitializeAccraMarkers()
{
	RegisteredMarkers.Empty();

	// Jamestown
	FStreetLifeMapMarker JamestownMarker;
	JamestownMarker.MarkerID = TEXT("LOC_Jamestown");
	JamestownMarker.Title = FText::FromString(TEXT("Jamestown - Fisherman's Wharf"));
	JamestownMarker.Type = EStreetLifeMarkerType::Safehouse;
	JamestownMarker.NormalizedMapCoords = FVector2D(0.28f, 0.78f);
	RegisteredMarkers.Add(JamestownMarker);

	// Makola
	FStreetLifeMapMarker MakolaMarker;
	MakolaMarker.MarkerID = TEXT("LOC_Makola");
	MakolaMarker.Title = FText::FromString(TEXT("Makola Central Market"));
	MakolaMarker.Type = EStreetLifeMarkerType::Shop;
	MakolaMarker.NormalizedMapCoords = FVector2D(0.38f, 0.62f);
	RegisteredMarkers.Add(MakolaMarker);

	// Osu Oxford Street
	FStreetLifeMapMarker OsuMarker;
	OsuMarker.MarkerID = TEXT("LOC_Osu");
	OsuMarker.Title = FText::FromString(TEXT("Osu Oxford Street"));
	OsuMarker.Type = EStreetLifeMarkerType::MainMission;
	OsuMarker.NormalizedMapCoords = FVector2D(0.55f, 0.60f);
	RegisteredMarkers.Add(OsuMarker);

	// Nkrumah Circle
	FStreetLifeMapMarker CircleMarker;
	CircleMarker.MarkerID = TEXT("LOC_Circle");
	CircleMarker.Title = FText::FromString(TEXT("Kwame Nkrumah Interchange"));
	CircleMarker.Type = EStreetLifeMarkerType::SideMission;
	CircleMarker.NormalizedMapCoords = FVector2D(0.42f, 0.44f);
	RegisteredMarkers.Add(CircleMarker);

	// Airport City
	FStreetLifeMapMarker AirportMarker;
	AirportMarker.MarkerID = TEXT("LOC_Airport");
	AirportMarker.Title = FText::FromString(TEXT("Airport City Commercial District"));
	AirportMarker.Type = EStreetLifeMarkerType::Landmark;
	AirportMarker.NormalizedMapCoords = FVector2D(0.68f, 0.35f);
	RegisteredMarkers.Add(AirportMarker);

	// East Legon
	FStreetLifeMapMarker EastLegonMarker;
	EastLegonMarker.MarkerID = TEXT("LOC_EastLegon");
	EastLegonMarker.Title = FText::FromString(TEXT("East Legon Luxury Quarter"));
	EastLegonMarker.Type = EStreetLifeMarkerType::Safehouse;
	EastLegonMarker.NormalizedMapCoords = FVector2D(0.78f, 0.22f);
	RegisteredMarkers.Add(EastLegonMarker);

	// Labadi Beach
	FStreetLifeMapMarker LabadiMarker;
	LabadiMarker.MarkerID = TEXT("LOC_Labadi");
	LabadiMarker.Title = FText::FromString(TEXT("Labadi Beachfront"));
	LabadiMarker.Type = EStreetLifeMarkerType::Landmark;
	LabadiMarker.NormalizedMapCoords = FVector2D(0.72f, 0.72f);
	RegisteredMarkers.Add(LabadiMarker);
}

FReply UStreetLifeWorldMapWidget::NativeOnMouseWheel(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	float WheelDelta = InMouseEvent.GetWheelDelta();
	if (WheelDelta > 0.0f)
	{
		ZoomIn();
	}
	else if (WheelDelta < 0.0f)
	{
		ZoomOut();
	}
	return FReply::Handled();
}

FReply UStreetLifeWorldMapWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (InMouseEvent.GetEffectingButton() == EKeys::LeftMouseButton)
	{
		bIsDraggingMap = true;
		LastMouseDragPos = InGeometry.AbsoluteToLocal(InMouseEvent.GetScreenSpacePosition());
		return FReply::Handled();
	}
	else if (InMouseEvent.GetEffectingButton() == EKeys::RightMouseButton)
	{
		// Place Waypoint at cursor position
		FVector2D LocalPos = InGeometry.AbsoluteToLocal(InMouseEvent.GetScreenSpacePosition());
		FVector2D CanvasSize = InGeometry.GetLocalSize();
		if (CanvasSize.X > 0.0f && CanvasSize.Y > 0.0f)
		{
			FVector2D Normalized(LocalPos.X / CanvasSize.X, LocalPos.Y / CanvasSize.Y);
			SetWaypoint(Normalized);
		}
		return FReply::Handled();
	}
	return FReply::Unhandled();
}

FReply UStreetLifeWorldMapWidget::NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (bIsDraggingMap)
	{
		FVector2D CurrentPos = InGeometry.AbsoluteToLocal(InMouseEvent.GetScreenSpacePosition());
		FVector2D Delta = CurrentPos - LastMouseDragPos;
		MapPanOffset += Delta;
		LastMouseDragPos = CurrentPos;
		UpdateMapTransform();
		return FReply::Handled();
	}
	return FReply::Unhandled();
}

FReply UStreetLifeWorldMapWidget::NativeOnMouseButtonUp(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (InMouseEvent.GetEffectingButton() == EKeys::LeftMouseButton)
	{
		bIsDraggingMap = false;
		return FReply::Handled();
	}
	return FReply::Unhandled();
}

void UStreetLifeWorldMapWidget::ZoomIn()
{
	CurrentZoomScale = FMath::Clamp(CurrentZoomScale + 0.25f, 0.75f, 3.0f);
	UpdateMapTransform();
}

void UStreetLifeWorldMapWidget::ZoomOut()
{
	CurrentZoomScale = FMath::Clamp(CurrentZoomScale - 0.25f, 0.75f, 3.0f);
	UpdateMapTransform();
}

void UStreetLifeWorldMapWidget::CenterOnPlayer()
{
	MapPanOffset = FVector2D::ZeroVector;
	CurrentZoomScale = 1.0f;
	UpdateMapTransform();
}

void UStreetLifeWorldMapWidget::CloseMap()
{
	AStreetLifePlayerController* PC = Cast<AStreetLifePlayerController>(GetOwningPlayer());
	if (PC)
	{
		PC->ToggleWorldMap();
	}
	else
	{
		RemoveFromParent();
	}
}

void UStreetLifeWorldMapWidget::SetWaypoint(const FVector2D& NormalizedCoords)
{
	if (Img_ActiveWaypoint)
	{
		Img_ActiveWaypoint->SetVisibility(ESlateVisibility::Visible);
		UCanvasPanelSlot* WaypointSlot = Cast<UCanvasPanelSlot>(Img_ActiveWaypoint->Slot);
		if (WaypointSlot)
		{
			WaypointSlot->SetPosition(FVector2D(NormalizedCoords.X * 1920.0f, NormalizedCoords.Y * 1080.0f));
		}
	}

	UStreetLifeGameInstance* GI = Cast<UStreetLifeGameInstance>(GetGameInstance());
	if (GI)
	{
		FStreetLifeNotificationData Note;
		Note.Type = EStreetLifeNotificationType::LocationDiscovered;
		Note.Title = FText::FromString(TEXT("GPS WAYPOINT SET"));
		Note.Message = FText::FromString(TEXT("Route calculated to destination marker."));
		Note.DurationSeconds = 2.5f;
		GI->PostNotification(Note);
	}
}

void UStreetLifeWorldMapWidget::ClearWaypoint()
{
	if (Img_ActiveWaypoint)
	{
		Img_ActiveWaypoint->SetVisibility(ESlateVisibility::Collapsed);
	}
}

void UStreetLifeWorldMapWidget::UpdateMapTransform()
{
	if (Img_AccraCityMap)
	{
		Img_AccraCityMap->SetRenderScale(FVector2D(CurrentZoomScale, CurrentZoomScale));
		Img_AccraCityMap->SetRenderTranslation(MapPanOffset);
	}
}
