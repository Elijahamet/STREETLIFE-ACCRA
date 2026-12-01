#pragma once
#include "CoreMinimal.h"
namespace ConstructorHelpers {
    template <typename T>
    struct FObjectFinder {
        T* Object = nullptr;
        FObjectFinder(const wchar_t*) {}
        bool Succeeded() const { return false; }
    };
}
