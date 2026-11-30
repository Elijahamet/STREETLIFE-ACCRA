#pragma once
#include "CoreMinimal.h"
class UComboBoxString {
public:
    FString GetSelectedOption() const { return FString(L"1920x1080"); }
    int32 GetSelectedIndex() const { return 0; }
    void SetSelectedIndex(int32) {}
};
