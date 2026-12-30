using UnityEditor;
using UnityEditor.Build;
using YooAsset.Editor;
using YooAsset;

public static class NewLifeBundles
{
    [MenuItem("NewLife/Build offline content")]
    public static void Build()
    {
        var settings = AssetBundleCollectorSettingData.Setting;
        const string path = "Assets/Bundles";
        if (!settings.Packages.Exists(p=>p.PackageName=="NewLife"))
        {
            var group = new AssetBundleCollectorGroup { GroupName = "Local" };
            group.Collectors.Add(new AssetBundleCollector {
                CollectPath = path, CollectorGUID = AssetDatabase.AssetPathToGUID(path)
            });
            var package = new AssetBundleCollectorPackage { PackageName = "NewLife", EnableAddressable = true };
            package.Groups.Add(group);
            settings.Packages.Add(package);
            EditorUtility.SetDirty(settings);
            AssetDatabase.SaveAssets();
        }
        var options = new BuiltinBuildParameters {
            BuildOutputRoot = AssetBundleBuilderHelper.GetDefaultBuildOutputRoot(),
            BuildinFileRoot = AssetBundleBuilderHelper.GetStreamingAssetsRoot(),
            BuildPipeline = nameof(BuiltinBuildPipeline),
            BuildBundleType = (int)EBuildBundleType.AssetBundle,
            BuildTarget = EditorUserBuildSettings.activeBuildTarget,
            PackageName = "NewLife", PackageVersion = System.DateTime.UtcNow.ToString("yyyyMMddHHmmssfff"),
            BuildinFileCopyOption = EBuildinFileCopyOption.ClearAndCopyAll,
            VerifyBuildingResult = true
        };
        var result = new BuiltinBuildPipeline().Run(options,true);
        if (!result.Success) throw new BuildFailedException(result.ErrorInfo);
        AssetDatabase.Refresh();
    }
}
