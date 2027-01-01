using UnityEditor;
using UnityEngine;
using System.IO;

public static class C4HeroSetup
{
    const string Folder="Assets/Art/Characters/C4Hero/";
    [MenuItem("NewLife/Art/重建 C4 黄外套预制体")]
    public static void Setup()
    {
        string path=Folder+"C4Hero.fbx";
        var imp=(ModelImporter)AssetImporter.GetAtPath(path);
        imp.materialImportMode=ModelImporterMaterialImportMode.None;
        imp.animationType=ModelImporterAnimationType.Human;
        imp.avatarSetup=ModelImporterAvatarSetup.CreateFromThisModel;
        imp.importAnimation=true;
        imp.importNormals=ModelImporterNormals.Import;
        imp.SaveAndReimport();
        const string prefabPath="Assets/Runtime/Blockout/Resources/C4Hero.prefab";
        // Retain the nested model instance ID used by the saved RainStreet bone overrides.
        bool existing=AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath)!=null;
        var root=existing ? PrefabUtility.LoadPrefabContents(prefabPath) : new GameObject("C4Hero");
        try
        {
            var model=AssetDatabase.LoadAssetAtPath<GameObject>(path);
            var obj=existing ? root.transform.GetChild(0).gameObject :
                (GameObject)PrefabUtility.InstantiatePrefab(model,root.transform);
            if (PrefabUtility.GetCorrespondingObjectFromSource(obj)!=model)
                throw new InvalidDataException("Unexpected nested C4 model");
            Configure(obj);
            if(!PrefabUtility.SaveAsPrefabAsset(root,prefabPath))
                throw new IOException("Could not save C4Hero");
        }
        finally
        {
            if(existing) PrefabUtility.UnloadPrefabContents(root);
            else Object.DestroyImmediate(root);
        }
        AssetDatabase.SaveAssets();
    }

    static void Configure(GameObject obj)
    {
        var anim=obj.GetComponentInChildren<Animator>();
        if (!anim || !anim.avatar || !anim.avatar.isValid || !anim.isHuman) throw new InvalidDataException("C4 humanoid import failed");
        anim.applyRootMotion=false;
        anim.runtimeAnimatorController=AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>("Assets/Art/Characters/Protagonist/Protagonist.controller");
        var shader=AssetDatabase.LoadAssetAtPath<Shader>(Folder+"C4Ink.shader");
        if (!shader || ShaderUtil.ShaderHasError(shader)) throw new InvalidDataException("C4 shader missing or invalid");
        var mat=AssetDatabase.LoadAssetAtPath<Material>(Folder+"Ink.mat");
        if(!mat){mat=new Material(shader);AssetDatabase.CreateAsset(mat,Folder+"Ink.mat");}
        var parts=obj.GetComponentsInChildren<SkinnedMeshRenderer>(true);
        if (parts.Length==0) throw new InvalidDataException("C4 meshes missing");
        long triangles=0;
        foreach(var part in parts)
        {
            var mesh=part.sharedMesh;
            if(!mesh || mesh.subMeshCount!=1 || !mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color)
                || part.bones.Length==0)
                throw new InvalidDataException("Invalid C4 part: "+part.name);
            part.sharedMaterial=mat;
            triangles+=mesh.GetIndexCount(0)/3;
        }
        Debug.Log($"C4Body parts={parts.Length} tris={triangles}");
        // Calibrated in motion. Imported bounding box includes animation padding.
        obj.transform.localScale=Vector3.one*1.065f;
        obj.transform.localPosition=Vector3.up*.032f;
    }
}
