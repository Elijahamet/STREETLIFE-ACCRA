using UnrealBuildTool;

public class StreetLifeAccra : ModuleRules
{
	public StreetLifeAccra(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"UMG",
			"Slate",
			"SlateCore",
			"CommonUI",
			"DeveloperSettings",
			"AudioMixer"
		});

		PrivateDependencyModuleNames.AddRange(new string[] {
		});
	}
}
