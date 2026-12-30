using System;
using System.Collections;
using NewLife.Config;
using SimpleJSON;
using UnityEngine;
using YooAsset;

namespace NewLife
{
    public static class NewLifeContent
    {
        public const string PackageName = "NewLife";

        public static Tables EditorTables()
        {
#if UNITY_EDITOR
            return new Tables(name => JSON.Parse(UnityEditor.AssetDatabase.LoadAssetAtPath<TextAsset>(
                $"Assets/Bundles/Config/{name}.json").text));
#else
            throw new InvalidOperationException("Use LoadOffline in players.");
#endif
        }

        // Only the application owns the package. Scene changes reuse the initialized package.
        public static IEnumerator LoadOffline(Action<Tables> ready)
        {
            if (!YooAssets.Initialized) YooAssets.Initialize();
            var package = YooAssets.TryGetPackage(PackageName) ?? YooAssets.CreatePackage(PackageName);
            if (package.InitializeStatus != EOperationStatus.Succeed)
            {
                var init = package.InitializeAsync(new OfflinePlayModeParameters {
                    BuildinFileSystemParameters = FileSystemParameters.CreateDefaultBuildinFileSystemParameters()
                });
                yield return init;
                if (init.Status != EOperationStatus.Succeed) throw new InvalidOperationException(init.Error);
            }
            YooAssets.SetDefaultPackage(package);
            var version = package.RequestPackageVersionAsync();
            yield return version;
            if (version.Status != EOperationStatus.Succeed) throw new InvalidOperationException(version.Error);
            var manifest = package.UpdatePackageManifestAsync(version.PackageVersion);
            yield return manifest;
            if (manifest.Status != EOperationStatus.Succeed) throw new InvalidOperationException(manifest.Error);
            var tables = new Tables(name => {
                var handle = package.LoadAssetSync<TextAsset>(name);
                try
                {
                    if (handle.Status != EOperationStatus.Succeed) throw new InvalidOperationException(handle.LastError);
                    return JSON.Parse(((TextAsset)handle.AssetObject).text);
                }
                finally { handle.Release(); }
            });
            Debug.Log($"[NewLife] Offline {version.PackageVersion} breakfast price={tables.TbBreakfast.Get(1).Price}");
            ready(tables);
        }
    }
}
