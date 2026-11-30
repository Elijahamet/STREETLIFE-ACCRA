#pragma once
#include "CoreMinimal.h"
#include "Input/Reply.h"
class UGameInstance;
class APlayerController;
class APawn;
class UWorld;
class UUserWidget {
public:
    virtual void NativeConstruct() {}
    virtual void NativeDestruct() {}
    virtual void NativeTick(const FGeometry&, float) {}
    virtual FReply NativeOnMouseWheel(const FGeometry&, const FPointerEvent&) { return FReply::Unhandled(); }
    virtual FReply NativeOnMouseButtonDown(const FGeometry&, const FPointerEvent&) { return FReply::Unhandled(); }
    virtual FReply NativeOnMouseMove(const FGeometry&, const FPointerEvent&) { return FReply::Unhandled(); }
    virtual FReply NativeOnMouseButtonUp(const FGeometry&, const FPointerEvent&) { return FReply::Unhandled(); }
    void AddToViewport(int32 = 0) {}
    void RemoveFromParent() {}
    bool IsInViewport() const { return true; }
    void SetVisibility(ESlateVisibility) {}
    void* TakeWidget() { return nullptr; }
    UGameInstance* GetGameInstance() const { return nullptr; }
    APlayerController* GetOwningPlayer() const { return nullptr; }
    APawn* GetOwningPlayerPawn() const { return nullptr; }
    UWorld* GetWorld() const { return nullptr; }
};
template <typename T, typename OwnerType>
T* CreateWidget(OwnerType*, void* = nullptr) { return new T(); }
template <typename T>
T* Cast(void*) { return nullptr; }
template <typename T>
T* NewObject(void*) { return new T(); }
class UEnum {
public:
    FText GetDisplayNameTextByValue(int64) const { return FText(); }
};
template <typename T>
const UEnum* StaticEnum() { return nullptr; }
