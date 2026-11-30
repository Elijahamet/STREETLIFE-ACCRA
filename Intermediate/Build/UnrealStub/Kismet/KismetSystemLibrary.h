#pragma once
#include "CoreMinimal.h"
namespace EQuitPreference { enum Type { Quit }; }
namespace UKismetSystemLibrary {
    inline void QuitGame(void*, void*, EQuitPreference::Type, bool) {}
}
