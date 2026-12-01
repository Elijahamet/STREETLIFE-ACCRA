#pragma once
#include "CoreMinimal.h"
class UInputComponent;
class UUserWidget;
class APawn;
class UWorld;

struct FInputModeGameOnly {};
struct FInputModeGameAndUI {
    void SetWidgetToFocus(void*) {}
    void SetLockMouseToViewportBehavior(int) {}
};
enum class EMouseLockMode { DoNotLock };

class AController {
public:
    FRotator GetControlRotation() const { return FRotator(); }
};

class APlayerController : public AController {
public:
    virtual void BeginPlay() {}
    virtual void SetupInputComponent() {}
    void SetInputMode(const FInputModeGameOnly&) {}
    void SetInputMode(const FInputModeGameAndUI&) {}
    APawn* GetPawn() const { return nullptr; }
    UWorld* GetWorld() const { return nullptr; }
    void Possess(APawn*) {}
    void SetViewTargetWithBlend(AActor*, float = 0.0f) {}
    bool bShowMouseCursor = false;
    UInputComponent* InputComponent = nullptr;
};
