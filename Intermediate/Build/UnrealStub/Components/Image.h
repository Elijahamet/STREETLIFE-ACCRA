#pragma once
#include "CoreMinimal.h"
class UImage {
public:
    void* Slot = nullptr;
    void SetRenderTransformAngle(float) {}
    void SetRenderScale(FVector2D) {}
    void SetRenderTranslation(FVector2D) {}
    void SetVisibility(ESlateVisibility) {}
};
