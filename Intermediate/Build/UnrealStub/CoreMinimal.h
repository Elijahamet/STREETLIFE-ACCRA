#pragma once

#ifndef UCLASS
#define UCLASS(...)
#endif
#ifndef USTRUCT
#define USTRUCT(...)
#endif
#ifndef UENUM
#define UENUM(...)
#endif
#ifndef UPROPERTY
#define UPROPERTY(...)
#endif
#ifndef UFUNCTION
#define UFUNCTION(...)
#endif
#ifndef GENERATED_BODY
#define GENERATED_BODY(...)
#endif
#ifndef UMETA
#define UMETA(...)
#endif
#ifndef STREETLIFEACCRA_API
#define STREETLIFEACCRA_API
#endif

typedef int int32;
typedef long long int64;
typedef unsigned char uint8;
typedef unsigned int uint32;
typedef unsigned long long uint64;

#ifndef TEXT
#define TEXT(x) L##x
#endif

struct FName
{
	const wchar_t* NameStr = nullptr;
	FName() = default;
	FName(const wchar_t* S) : NameStr(S) {}
	bool operator==(const FName& Other) const { return true; }
	bool operator!=(const FName& Other) const { return false; }
	const wchar_t* ToString() const { return NameStr ? NameStr : L""; }
};
static const FName NAME_None = FName(L"None");

struct FString
{
	const wchar_t* Str = nullptr;
	FString() = default;
	FString(const wchar_t* S) : Str(S) {}
	bool IsEmpty() const { return Str == nullptr || Str[0] == L'\0'; }
	const wchar_t* operator*() const { return Str ? Str : L""; }
	FString TrimStartAndEnd() const { return *this; }
	bool Contains(const wchar_t* Sub) const { return false; }
	static FString Printf(const wchar_t* Fmt, ...);
};

struct FText
{
	FString Str;
	FText() = default;
	FText(const FString& S) : Str(S) {}
	FText(const wchar_t* S) : Str(S) {}
	static FText FromString(const FString& S) { return FText(S); }
	static FText AsNumber(int64 Val) { return FText(L"0"); }
	static FText GetEmpty() { return FText(); }
	static FText Format(const FText& Fmt, const FText& A, const FText& B = FText()) { return Fmt; }
	bool IsEmpty() const { return Str.IsEmpty(); }
	bool EqualTo(const FText& Other) const { return true; }
	FString ToString() const { return Str; }
};

struct FVector
{
	float X = 0.0f, Y = 0.0f, Z = 0.0f;
	FVector() = default;
	FVector(float InX, float InY, float InZ) : X(InX), Y(InY), Z(InZ) {}
	static const FVector ZeroVector;
};

struct FVector2D
{
	float X = 0.0f, Y = 0.0f;
	FVector2D() = default;
	FVector2D(float InX, float InY) : X(InX), Y(InY) {}
	static const FVector2D ZeroVector;
};

struct FRotator
{
	float Pitch = 0.0f, Yaw = 0.0f, Roll = 0.0f;
};

struct FLinearColor
{
	float R = 0.0f, G = 0.0f, B = 0.0f, A = 1.0f;
	FLinearColor() = default;
	FLinearColor(float InR, float InG, float InB, float InA = 1.0f) : R(InR), G(InG), B(InB), A(InA) {}
};

struct FSlateColor
{
	FLinearColor Color;
	FSlateColor() = default;
	FSlateColor(const FLinearColor& InColor) : Color(InColor) {}
};

struct FDateTime
{
	static FDateTime Now() { return FDateTime(); }
};

struct FIntPoint
{
	int32 X = 0, Y = 0;
	FIntPoint() = default;
	FIntPoint(int32 InX, int32 InY) : X(InX), Y(InY) {}
};

template <typename T>
class TArray
{
public:
	T* DataPtr = nullptr;
	int32 Count = 0;
	TArray() = default;
	int32 Num() const { return Count; }
	void Add(const T&) {}
	void Empty() { Count = 0; }
	void RemoveAt(int32) {}
	T& operator[](int32 Index) { static T Dummy; return Dummy; }
	const T& operator[](int32 Index) const { static T Dummy; return Dummy; }
	const T* begin() const { return nullptr; }
	const T* end() const { return nullptr; }
	T* begin() { return nullptr; }
	T* end() { return nullptr; }
	const T& Last() const { static T Dummy; return Dummy; }
};

template <typename T>
using TObjectPtr = T*;

template <typename T>
using TSubclassOf = T*;

template <typename T>
struct TSoftObjectPtr
{
	T* Ptr = nullptr;
	TSoftObjectPtr() = default;
	TSoftObjectPtr(decltype(nullptr)) : Ptr(nullptr) {}
};

namespace FMath
{
	template <typename T>
	inline T Clamp(T X, T Min, T Max) { return (X < Min) ? Min : ((X > Max) ? Max : X); }
	inline int32 RoundToInt(float X) { return (int32)X; }
}

enum class ESlateVisibility : uint8
{
	Visible,
	Collapsed,
	Hidden,
	HitTestInvisible,
	SelfHitTestInvisible
};

namespace EKeys
{
	struct FKey { const wchar_t* Name; bool operator==(const FKey& O) const { return true; } };
	static const FKey LeftMouseButton{ L"LeftMouseButton" };
	static const FKey RightMouseButton{ L"RightMouseButton" };
}

#define DECLARE_DYNAMIC_MULTICAST_DELEGATE(DelegateName) \
	struct DelegateName { \
		template <typename UserClass, typename FuncPtr> void AddDynamic(UserClass*, FuncPtr) {} \
		void Broadcast() {} \
	};

#define DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(DelegateName, Param1Type, Param1Name) \
	struct DelegateName { \
		template <typename UserClass, typename FuncPtr> void AddDynamic(UserClass*, FuncPtr) {} \
		void Broadcast(Param1Type) {} \
	};

#define DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(DelegateName, P1Type, P1Name, P2Type, P2Name) \
	struct DelegateName { \
		template <typename UserClass, typename FuncPtr> void AddDynamic(UserClass*, FuncPtr) {} \
		void Broadcast(P1Type, P2Type) {} \
	};

#define DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(DelegateName, P1Type, P1Name, P2Type, P2Name, P3Type, P3Name) \
	struct DelegateName { \
		template <typename UserClass, typename FuncPtr> void AddDynamic(UserClass*, FuncPtr) {} \
		void Broadcast(P1Type, P2Type, P3Type) {} \
	};

#define DECLARE_LOG_CATEGORY_EXTERN(...)
#define DEFINE_LOG_CATEGORY(...)
#define IMPLEMENT_PRIMARY_GAME_MODULE(...)
