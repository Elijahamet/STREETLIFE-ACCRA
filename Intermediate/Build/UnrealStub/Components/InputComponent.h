#pragma once
#include "CoreMinimal.h"
enum EInputEvent { IE_Pressed, IE_Released };
class UInputComponent {
public:
    template <typename UserClass, typename FuncPtr>
    void BindAction(const char*, EInputEvent, UserClass*, FuncPtr) {}
    template <typename UserClass, typename FuncPtr>
    void BindAxis(const char*, UserClass*, FuncPtr) {}
};
