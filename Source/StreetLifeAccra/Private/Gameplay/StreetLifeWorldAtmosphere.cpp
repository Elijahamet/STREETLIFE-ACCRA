#include "Gameplay/StreetLifeWorldAtmosphere.h"
#include "Components/AudioComponent.h"

AStreetLifeWorldAtmosphere::AStreetLifeWorldAtmosphere()
{
	PrimaryActorTick.bCanEverTick = true;
	AmbientCityAudio = CreateDefaultSubobject<UAudioComponent>(TEXT("AmbientCityAudio"));

	CurrentHour24 = StartHour24;
	SyncAccumulator = 0.0f;
	LastBroadcastMinute = -1;
	bCurrentlyNight = false;
	CurrentWeather = EStreetLifeWeatherState::HumidHaze;
}

void AStreetLifeWorldAtmosphere::BeginPlay()
{
	Super::BeginPlay();
	CurrentHour24 = StartHour24;
	ApplyLightingAndAudio(true);
}

void AStreetLifeWorldAtmosphere::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	CurrentHour24 += (InGameMinutesPerRealSecond / 60.0f) * DeltaTime;
	if (CurrentHour24 >= 24.0f)
	{
		CurrentHour24 -= 24.0f;
	}

	SyncAccumulator += DeltaTime;
	if (SyncAccumulator >= 0.25f)
	{
		SyncAccumulator = 0.0f;
		ApplyLightingAndAudio(false);
	}
}

void AStreetLifeWorldAtmosphere::SetTimeOfDay(float InHours24)
{
	CurrentHour24 = FMath::Clamp(InHours24, 0.0f, 23.99f);
	ApplyLightingAndAudio(true);
}

void AStreetLifeWorldAtmosphere::SetWeatherState(EStreetLifeWeatherState NewWeather)
{
	if (CurrentWeather != NewWeather)
	{
		CurrentWeather = NewWeather;
		OnWeatherChanged.Broadcast(CurrentWeather);
		ApplyLightingAndAudio(true);
	}
}

void AStreetLifeWorldAtmosphere::ApplyLightingAndAudio(bool bForceEvents)
{
	const int32 Hours = (int32)CurrentHour24;
	const int32 Minutes = (int32)((CurrentHour24 - (float)Hours) * 60.0f);
	const bool bShouldBeNight = (CurrentHour24 < 6.0f || CurrentHour24 >= 18.25f);

	// Sun angle: 06:00 -> 0 deg (sunrise), 12:00 -> -90 deg (zenith), 18:00 -> -180 deg (sunset)
	const float SunPitch = -((CurrentHour24 - 6.0f) / 12.0f) * 180.0f;
	const float SunIntensity = bShouldBeNight ? 0.08f : 1.0f;

	if (DirectionalSunActor)
	{
		DirectionalSunActor->SetActorRotation(FRotator(SunPitch, -45.0f, 0.0f));
	}
	OnSunElevationUpdated(SunPitch, SunIntensity);

	if (bForceEvents || bShouldBeNight != bCurrentlyNight)
	{
		bCurrentlyNight = bShouldBeNight;
		OnStreetLightsStateChanged(bCurrentlyNight);

		if (AmbientCityAudio)
		{
			USoundBase* TargetAmbience = (CurrentWeather == EStreetLifeWeatherState::TropicalRain)
				? Sound_TropicalRainAmbience
				: (bCurrentlyNight ? Sound_NightCityAmbience : Sound_DayCityAmbience);

			if (TargetAmbience)
			{
				AmbientCityAudio->SetSound(TargetAmbience);
				AmbientCityAudio->Play();
			}
		}
	}

	const int32 TotalMinutes = Hours * 60 + Minutes;
	if (bForceEvents || TotalMinutes != LastBroadcastMinute)
	{
		LastBroadcastMinute = TotalMinutes;
		OnTimeOfDayUpdated.Broadcast(Hours, Minutes, bCurrentlyNight);
	}
}
