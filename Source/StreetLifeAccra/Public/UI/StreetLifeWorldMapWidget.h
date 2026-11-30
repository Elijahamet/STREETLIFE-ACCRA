#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "StreetLifeUITypes.h"
#include "StreetLifeWorldMapWidget.generated.h"

class UCanvasPanel;
class UImage;
class UTextBlock;
class UButton;
class UScrollBox;

UCLASS()
class STREETLIFEACCRA_API UStreetLifeWorldMapWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void NativeConstruct() override;
	virtual FReply NativeOnMouseWheel(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseButtonUp(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;

	// Map Controls
	UFUNCTION(BlueprintCallable, Category = "Map")
	void ZoomIn();

	UFUNCTION(BlueprintCallable, Category = "Map")
	void ZoomOut();

	UFUNCTION(BlueprintCallable, Category = "Map")
	void CenterOnPlayer();

	UFUNCTION(BlueprintCallable, Category = "Map")
	void CloseMap();

	UFUNCTION(BlueprintCallable, Category = "Map")
	void SetWaypoint(const FVector2D& NormalizedCoords);

	UFUNCTION(BlueprintCallable, Category = "Map")
	void ClearWaypoint();

protected:
	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UCanvasPanel> MapCanvas;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UImage> Img_AccraCityMap;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UImage> Img_PlayerIcon;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UImage> Img_ActiveWaypoint;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UTextBlock> Text_CurrentDistrict;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> Text_Coordinates;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_ZoomIn;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_ZoomOut;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_CenterPlayer;

	UPROPERTY(meta = (BindWidget))
	TObjectPtr<UButton> Btn_Close;

	// Pan & Zoom state
	float CurrentZoomScale;
	FVector2D MapPanOffset;
	bool bIsDraggingMap;
	FVector2D LastMouseDragPos;

	// Markers
	UPROPERTY(BlueprintReadOnly, Category = "Map")
	TArray<FStreetLifeMapMarker> RegisteredMarkers;

	void InitializeAccraMarkers();
	void UpdateMapTransform();
};
