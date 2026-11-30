using UnrealBuildTool;
using System.Collections.Generic;

public class StreetLifeAccraTarget : TargetRules
{
	public StreetLifeAccraTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V4;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_4;
		ExtraModuleNames.Add("StreetLifeAccra");
	}
}
