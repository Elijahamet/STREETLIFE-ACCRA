#pragma once
#include "CoreMinimal.h"
struct FOnButtonClickedEvent {
    template <typename UserClass, typename FuncPtr> void AddDynamic(UserClass*, FuncPtr) {}
};
class UButton {
public:
    FOnButtonClickedEvent OnClicked;
    void SetIsEnabled(bool) {}
    void AddChild(void*) {}
};
