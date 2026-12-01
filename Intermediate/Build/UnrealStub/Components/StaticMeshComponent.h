#pragma once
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
