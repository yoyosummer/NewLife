using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;

public static class RainStreetBuild
{
    const string Scene = "Assets/Scenes/RainStreet.unity";

    [MenuItem("NewLife/Art/打开南川路雨街")]
    public static void Open()
    {
        if (EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
            EditorSceneManager.OpenScene(Scene);
    }

    [MenuItem("NewLife/Art/构建雨街试玩版 (macOS)")]
    public static void Build()
    {
        var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions {
            scenes=new[] {Scene},
            target=BuildTarget.StandaloneOSX,
            locationPathName="Builds/RainStreet/NewLifeRain.app"
        });
        if (report.summary.result!=BuildResult.Succeeded)
            throw new BuildFailedException(report.summary.result.ToString());
    }
}
