#!/usr/bin/env python3
"""
Generates complete Unreal Engine C++ SDK stub headers, *.generated.h headers,
and compile_commands.json for clangd in Antigravity IDE / VS Code.
"""

import os
import json

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WORKSPACE_DIR = os.path.abspath(os.path.join(ROOT_DIR, ".."))
STUB_DIR = os.path.join(ROOT_DIR, "Intermediate", "Build", "UnrealStub")

os.makedirs(STUB_DIR, exist_ok=True)

# List of engine stub files to generate
STUBS = {
    "Engine/DataTable.h": """#pragma once
#include "CoreMinimal.h"
struct FTableRowBase { virtual ~FTableRowBase() = default; };
""",

    "Engine/Texture2D.h": """#pragma once
#include "CoreMinimal.h"
class UTexture2D {};
""",

    "Sound/SoundBase.h": """#pragma once
#include "CoreMinimal.h"
class USoundBase {};
""",

    "GameFramework/SaveGame.h": """#pragma once
#include "CoreMinimal.h"
class USaveGame { public: static class UClass* StaticClass() { return nullptr; } };
""",

    "Engine/GameInstance.h": """#pragma once
#include "CoreMinimal.h"
class UWorld;
class UGameInstance {
public:
    virtual void Init() {}
    UWorld* GetWorld() const { return nullptr; }
};
""",

    "GameFramework/Pawn.h": """#pragma once
#include "CoreMinimal.h"
class AController;
class UInputComponent;
class APawn : public AActor {
public:
    virtual void SetupPlayerInputComponent(UInputComponent*) {}
    void AddMovementInput(const FVector&, float = 1.0f) {}
    void AddControllerYawInput(float) {}
    void AddControllerPitchInput(float) {}
    FVector GetVelocity() const { return FVector(); }
    AController* GetController() const { return nullptr; }
    AController* Controller = nullptr;
    bool bUseControllerRotationPitch = false;
    bool bUseControllerRotationYaw = false;
    bool bUseControllerRotationRoll = false;
};
""",

    "GameFramework/Character.h": """#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
class UCharacterMovementComponent;
class AController;
class ACharacter : public APawn {
public:
    virtual void Landed(const FHitResult&) {}
    virtual float TakeDamage(float, struct FDamageEvent const&, AController*, AActor*) { return 0.0f; }
    void Jump() {}
    UCharacterMovementComponent* GetCharacterMovement() const { return nullptr; }
};
""",

    "GameFramework/CharacterMovementComponent.h": """#pragma once
#include "CoreMinimal.h"
class UCharacterMovementComponent {
public:
    bool bOrientRotationToMovement = true;
    FRotator RotationRate;
    float MaxWalkSpeed = 460.0f;
    float JumpZVelocity = 540.0f;
    float AirControl = 0.35f;
    float GroundFriction = 8.0f;
    float BrakingDecelerationWalking = 1800.0f;
    bool IsFalling() const { return false; }
    FVector GetCurrentAcceleration() const { return FVector(); }
};
""",

    "GameFramework/SpringArmComponent.h": """#pragma once
#include "CoreMinimal.h"
class USpringArmComponent {
public:
    void SetupAttachment(void*) {}
    float TargetArmLength = 300.0f;
    FVector SocketOffset;
    bool bUsePawnControlRotation = true;
    bool bDoCollisionTest = true;
    bool bEnableCameraLag = true;
    float CameraLagSpeed = 9.0f;
    bool bEnableCameraRotationLag = true;
    float CameraRotationLagSpeed = 12.0f;
};
""",

    "Camera/CameraComponent.h": """#pragma once
#include "CoreMinimal.h"
class UCameraComponent {
public:
    void SetupAttachment(void*) {}
    bool bUsePawnControlRotation = false;
    float FieldOfView = 88.0f;
    void SetFieldOfView(float F) { FieldOfView = F; }
    FVector GetComponentLocation() const { return FVector(); }
    FVector GetForwardVector() const { return FVector(1,0,0); }
};
""",

    "Components/AudioComponent.h": """#pragma once
#include "CoreMinimal.h"
class USoundBase;
class UAudioComponent {
public:
    void SetSound(USoundBase*) {}
    void Play(float = 0.0f) {}
    void Stop() {}
    void SetPitchMultiplier(float) {}
};
""",

    "UObject/Interface.h": """#pragma once
#include "CoreMinimal.h"
class UInterface {};
""",

    "GameFramework/PlayerController.h": """#pragma once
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
""",

    "GameFramework/GameModeBase.h": """#pragma once
#include "CoreMinimal.h"
class APlayerController;
class AGameModeBase {
public:
    virtual void BeginPlay() {}
    void* PlayerControllerClass = nullptr;
    void* DefaultPawnClass = nullptr;
};
""",

    "GameFramework/GameUserSettings.h": """#pragma once
#include "CoreMinimal.h"
namespace EWindowMode { enum Type { Fullscreen, WindowedFullscreen, Windowed }; }
class UGameUserSettings {
public:
    bool IsVSyncEnabled() const { return true; }
    int32 GetOverallScalabilityLevel() const { return 2; }
    void SetScreenResolution(FIntPoint) {}
    void SetFullscreenMode(EWindowMode::Type) {}
    void SetVSyncEnabled(bool) {}
    void SetOverallScalabilityLevel(int32) {}
    void ApplySettings(bool) {}
};
""",

    "Engine/Engine.h": """#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameUserSettings.h"
class UEngine {
public:
    UGameUserSettings* GetGameUserSettings() { static UGameUserSettings S; return &S; }
};
extern UEngine* GEngine;
""",

    "Engine/World.h": """#pragma once
#include "CoreMinimal.h"
class UWorld {
public:
    bool LineTraceSingleByChannel(FHitResult&, const FVector&, const FVector&, ECollisionChannel, const FCollisionQueryParams&) { return false; }
    template <typename T> T* SpawnActor() { return nullptr; }
};
""",

    "Animation/AnimInstance.h": """#pragma once
#include "CoreMinimal.h"
class APawn;
class UAnimInstance {
public:
    virtual void NativeInitializeAnimation() {}
    virtual void NativeUpdateAnimation(float) {}
    APawn* TryGetPawnOwner() const { return nullptr; }
};
""",

    "Engine/StaticMesh.h": """#pragma once
#include "CoreMinimal.h"
class UStaticMesh {};
""",

    "Materials/MaterialInstanceDynamic.h": """#pragma once
#include "CoreMinimal.h"
class UMaterialInstanceDynamic {
public:
    void SetVectorParameterValue(const wchar_t*, const FLinearColor&) {}
};
""",

    "Components/StaticMeshComponent.h": """#pragma once
#include "CoreMinimal.h"
class UStaticMesh;
class UMaterialInstanceDynamic;
class UStaticMeshComponent : public USceneComponent {
public:
    void SetStaticMesh(UStaticMesh*) {}
    void SetRelativeLocation(const FVector&) {}
    void SetRelativeRotation(const FRotator&) {}
    void SetRelativeScale3D(const FVector&) {}
    void SetWorldScale3D(const FVector&) {}
    void SetCollisionProfileName(const wchar_t*) {}
    void SetupAttachment(void*) {}
    void RegisterComponent() {}
    UMaterialInstanceDynamic* CreateAndSetMaterialInstanceDynamic(int32) { return nullptr; }
};
""",

    "UObject/ConstructorHelpers.h": """#pragma once
#include "CoreMinimal.h"
namespace ConstructorHelpers {
    template <typename T>
    struct FObjectFinder {
        T* Object = nullptr;
        FObjectFinder(const wchar_t*) {}
        bool Succeeded() const { return false; }
    };
}
""",

    "Input/Reply.h": """#pragma once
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
""",

    "Blueprint/UserWidget.h": """#pragma once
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
""",

    "Components/Button.h": """#pragma once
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
""",

    "Components/TextBlock.h": """#pragma once
#include "CoreMinimal.h"
class UTextBlock {
public:
    void SetText(const FText&) {}
    void SetColorAndOpacity(FSlateColor) {}
    void SetVisibility(ESlateVisibility) {}
};
""",

    "Components/ProgressBar.h": """#pragma once
#include "CoreMinimal.h"
class UProgressBar {
public:
    void SetPercent(float) {}
};
""",

    "Components/Image.h": """#pragma once
#include "CoreMinimal.h"
class UImage {
public:
    void* Slot = nullptr;
    void SetRenderTransformAngle(float) {}
    void SetRenderScale(FVector2D) {}
    void SetRenderTranslation(FVector2D) {}
    void SetVisibility(ESlateVisibility) {}
};
""",

    "Components/Slider.h": """#pragma once
#include "CoreMinimal.h"
class USlider {
public:
    float GetValue() const { return 1.0f; }
    void SetValue(float) {}
};
""",

    "Components/CheckBox.h": """#pragma once
#include "CoreMinimal.h"
class UCheckBox {
public:
    bool IsChecked() const { return true; }
    void SetIsChecked(bool) {}
};
""",

    "Components/ComboBoxString.h": """#pragma once
#include "CoreMinimal.h"
class UComboBoxString {
public:
    FString GetSelectedOption() const { return FString(L"1920x1080"); }
    int32 GetSelectedIndex() const { return 0; }
    void SetSelectedIndex(int32) {}
};
""",

    "Components/EditableTextBox.h": """#pragma once
#include "CoreMinimal.h"
class UEditableTextBox {
public:
    FText GetText() const { return FText(); }
    void SetText(const FText&) {}
};
""",

    "Components/ScrollBox.h": """#pragma once
#include "CoreMinimal.h"
class UScrollBox {
public:
    void ClearChildren() {}
    void AddChild(void*) {}
};
""",

    "Components/VerticalBox.h": """#pragma once
#include "CoreMinimal.h"
class UVerticalBox {
public:
    void ClearChildren() {}
    void AddChild(void*) {}
};
""",

    "Components/CanvasPanel.h": """#pragma once
#include "CoreMinimal.h"
class UCanvasPanel {};
""",

    "Components/CanvasPanelSlot.h": """#pragma once
#include "CoreMinimal.h"
class UCanvasPanelSlot {
public:
    void SetPosition(FVector2D) {}
};
""",

    "Components/WidgetSwitcher.h": """#pragma once
#include "CoreMinimal.h"
class UWidgetSwitcher {
public:
    void SetActiveWidgetIndex(int32) {}
};
""",

    "Components/Border.h": """#pragma once
#include "CoreMinimal.h"
class UBorder {
public:
    void SetBrushColor(FLinearColor) {}
};
""",

    "Components/InputComponent.h": """#pragma once
#include "CoreMinimal.h"
enum EInputEvent { IE_Pressed, IE_Released };
class UInputComponent {
public:
    template <typename UserClass, typename FuncPtr>
    void BindAction(const char*, EInputEvent, UserClass*, FuncPtr) {}
    template <typename UserClass, typename FuncPtr>
    void BindAxis(const char*, UserClass*, FuncPtr) {}
};
""",

    "Kismet/GameplayStatics.h": """#pragma once
#include "CoreMinimal.h"
class USaveGame;
class USoundBase;
class UWorld;
namespace UGameplayStatics {
    inline USaveGame* CreateSaveGameObject(void*) { return nullptr; }
    inline bool SaveGameToSlot(USaveGame*, const FString&, int32) { return true; }
    inline USaveGame* LoadGameFromSlot(const FString&, int32) { return nullptr; }
    inline bool DoesSaveGameExist(const FString&, int32) { return true; }
    inline void SetGamePaused(UWorld*, bool) {}
    inline void OpenLevel(UWorld*, FName) {}
    inline void PlaySound2D(const void*, USoundBase*) {}
    inline void PlaySoundAtLocation(const void*, USoundBase*, const FVector&) {}
}
""",

    "Kismet/KismetSystemLibrary.h": """#pragma once
#include "CoreMinimal.h"
namespace EQuitPreference { enum Type { Quit }; }
namespace UKismetSystemLibrary {
    inline void QuitGame(void*, void*, EQuitPreference::Type, bool) {}
}
""",
}

# Generate Stubs
for subpath, content in STUBS.items():
    full_path = os.path.join(STUB_DIR, subpath)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
print(f"Generated {len(STUBS)} Unreal Engine SDK stub headers in {STUB_DIR}")

# Generate *.generated.h stubs
HEADERS = [
    "StreetLifeAccra",
    "StreetLifeUITypes",
    "StreetLifeSaveGame",
    "StreetLifeGameInstance",
    "StreetLifeGameMode",
    "StreetLifePlayerController",
    "StreetLifeGameplayTypes",
    "StreetLifeInteractableInterface",
    "StreetLifeCharacter",
    "StreetLifeCharacterAnimInstance",
    "StreetLifeInteractableProp",
    "StreetLifeNeighbourhoodBuilder",
    "StreetLifeVehiclePawn",
    "StreetLifeWorldAtmosphere",
    "StreetLifeMainMenuWidget",
    "StreetLifeNewGameWidget",
    "StreetLifeCharacterCreationWidget",
    "StreetLifeHUDWidget",
    "StreetLifePauseMenuWidget",
    "StreetLifeWorldMapWidget",
    "StreetLifeMissionWidget",
    "StreetLifeInventoryWidget",
    "StreetLifeSettingsWidget",
    "StreetLifeNotificationWidget",
    "StreetLifeDialogueWidget",
    "StreetLifeConfirmationDialog",
]

for name in HEADERS:
    gen_file = os.path.join(STUB_DIR, f"{name}.generated.h")
    with open(gen_file, "w", encoding="utf-8") as f:
        f.write(f"// Generated stub for {name}\n#pragma once\n")
print(f"Generated {len(HEADERS)} *.generated.h stubs")

# Generate compile_commands.json
source_dir = os.path.join(ROOT_DIR, "Source", "StreetLifeAccra")
public_dir = os.path.join(source_dir, "Public")
private_dir = os.path.join(source_dir, "Private")
ui_public = os.path.join(public_dir, "UI")
gameplay_public = os.path.join(public_dir, "Gameplay")
chars_public = os.path.join(public_dir, "Characters")
env_public = os.path.join(public_dir, "Environment")
ui_private = os.path.join(private_dir, "UI")

include_flags = [
    f"-I{source_dir}",
    f"-I{public_dir}",
    f"-I{ui_public}",
    f"-I{gameplay_public}",
    f"-I{chars_public}",
    f"-I{env_public}",
    f"-I{STUB_DIR}",
    "-std=c++20",
    "-DSTREETLIFEACCRA_API=",
    "-DUE_BUILD_DEVELOPMENT=1",
    "-DWITH_EDITOR=1",
    "-Wno-unknown-pragmas"
]

entries = []
for root, _, files in os.walk(source_dir):
    for f in files:
        if f.endswith(".cpp") or f.endswith(".h"):
            file_path = os.path.join(root, f)
            lang_flag = ["-x", "c++-header"] if f.endswith(".h") else ["-x", "c++"]
            cmd = ["clang++"] + lang_flag + include_flags + ["-c", file_path]
            entries.append({
                "directory": ROOT_DIR,
                "command": " ".join(cmd),
                "file": file_path
            })

for dest in [os.path.join(ROOT_DIR, "compile_commands.json"), os.path.join(WORKSPACE_DIR, "compile_commands.json")]:
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2)
print("Generated compile_commands.json in project and workspace roots")

# Generate .clangd configuration
clangd_config = f"""CompileFlags:
  Add:
    - -I{source_dir.replace('\\\\', '/')}
    - -I{public_dir.replace('\\\\', '/')}
    - -I{ui_public.replace('\\\\', '/')}
    - -I{gameplay_public.replace('\\\\', '/')}
    - -I{chars_public.replace('\\\\', '/')}
    - -I{env_public.replace('\\\\', '/')}
    - -I{STUB_DIR.replace('\\\\', '/')}
    - -std=c++20
    - -DSTREETLIFEACCRA_API=
    - -DUE_BUILD_DEVELOPMENT=1
    - -DWITH_EDITOR=1
    - -Wno-unknown-pragmas
    - -Wno-macro-redefined

Diagnostics:
  Suppress:
    - "drv_argument_not_allowed_with"
    - "pp_file_not_found"
    - "unknown_typename"
    - "drv_unknown_argument"
"""

for dest in [os.path.join(ROOT_DIR, ".clangd"), os.path.join(WORKSPACE_DIR, ".clangd")]:
    with open(dest, "w", encoding="utf-8") as f:
        f.write(clangd_config)
print("Generated .clangd configuration in project and workspace roots")

# Generate .vscode/settings.json to configure clangd
vscode_settings = {
    "clangd.arguments": [
        "--compile-commands-dir=" + ROOT_DIR.replace('\\', '/'),
        "--background-index",
        "-j=4",
        "--header-insertion=never"
    ],
    "C_Cpp.default.compileCommands": ROOT_DIR.replace('\\', '/') + "/compile_commands.json",
    "files.associations": {
        "*.h": "cpp",
        "*.cpp": "cpp",
        "*.ini": "ini"
    }
}

for vdir in [os.path.join(ROOT_DIR, ".vscode"), os.path.join(WORKSPACE_DIR, ".vscode")]:
    os.makedirs(vdir, exist_ok=True)
    with open(os.path.join(vdir, "settings.json"), "w", encoding="utf-8") as f:
        json.dump(vscode_settings, f, indent=2)

print("Setup completed successfully!")
