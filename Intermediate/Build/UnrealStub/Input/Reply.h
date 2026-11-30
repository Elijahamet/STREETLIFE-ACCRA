#pragma once
#include "CoreMinimal.h"
struct FReply {
    static FReply Handled() { return FReply(); }
    static FReply Unhandled() { return FReply(); }
};
struct FGeometry {
    FVector2D AbsoluteToLocal(FVector2D) const { return FVector2D(); }
    FVector2D GetLocalSize() const { return FVector2D(1920, 1080); }
};
struct FPointerEvent {
	float GetWheelDelta() const { return 0.0f; }
    EKeys::FKey GetEffectingButton() const { return EKeys::LeftMouseButton; }
    FVector2D GetScreenSpacePosition() const { return FVector2D(); }
};
