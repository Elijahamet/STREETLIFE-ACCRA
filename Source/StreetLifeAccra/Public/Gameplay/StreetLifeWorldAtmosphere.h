#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Gameplay/StreetLifeGameplayTypes.h"
#include "Sound/SoundBase.h"
#include "StreetLifeWorldAtmosphere.generated.h"

class UAudioComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FOnTimeOfDayUpdatedSignature, int32, Hours, int32, Minutes, bool, bIsNightTime);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnWeatherChangedSignature, EStreetLifeWeatherState, NewWeather);

UCLASS()
class STREETLIFEACCRA_API AStreetLifeWorldAtmosphere : public AActor
{
	GENERATED_BODY()

public:
	AStreetLifeWorldAtmosphere();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Atmosphere")
	void SetTimeOfDay(float InHours24);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Atmosphere")
	void SetWeatherState(EStreetLifeWeatherState NewWeather);

	UFUNCTION(BlueprintCallable, Category = "StreetLife|Atmosphere")
	bool IsNightTime() const { return bCurrentlyNight; }

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Atmosphere")
	FOnTimeOfDayUpdatedSignature OnTimeOfDayUpdated;

	UPROPERTY(BlueprintAssignable, Category = "StreetLife|Atmosphere")
	FOnWeatherChangedSignature OnWeatherChanged;

protected:
	// Directional Sun Actor assigned in the Accra Level
	UPROPERTY(EditInstanceOnly, BlueprintReadWrite, Category = "StreetLife|Atmosphere")
	TObjectPtr<AActor> DirectionalSunActor;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "StreetLife|Audio")
	TObjectPtr<UAudioComponent> AmbientCityAudio;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_DayCityAmbience;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_NightCityAmbience;

	UPROPERTY(EditDefaultsOnly, Category = "StreetLife|Audio")
	TObjectPtr<USoundBase> Sound_TropicalRainAmbience;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "StreetLife|Time")
	float StartHour24 = 14.33f; // 14:20 afternoon arrival

	// 1.0 real second = 1 in-game minute by default for noticeable sun progression
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "StreetLife|Time")
	float InGameMinutesPerRealSecond = 0.5f;

	UFUNCTION(BlueprintImplementableEvent, Category = "StreetLife|Atmosphere")
	void OnStreetLightsStateChanged(bool bTurnOnStreetLights);

	UFUNCTION(BlueprintImplementableEvent, Category = "StreetLife|Atmosphere")
	void OnSunElevationUpdated(float PitchDegrees, float SunIntensityNormalized);

private:
	float CurrentHour24;
	float SyncAccumulator;
	int32 LastBroadcastMinute;
	bool bCurrentlyNight;
	EStreetLifeWeatherState CurrentWeather;

	void ApplyLightingAndAudio(bool bForceEvents);
};
