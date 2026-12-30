using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;

public static class MorningPreviewBuild
{
    [MenuItem("NewLife/Art/构建南川路试玩版 (macOS)")]
    public static void Build()
    {
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/Nanchuan.unity" },
            target = BuildTarget.StandaloneOSX,
            locationPathName = "Builds/Morning/NewLife.app",
            extraScriptingDefines = new[] { "NEWLIFE_MORNING_PREVIEW" }
        });
        if (report.summary.result != BuildResult.Succeeded)
            throw new BuildFailedException(report.summary.result.ToString());
    }
}
