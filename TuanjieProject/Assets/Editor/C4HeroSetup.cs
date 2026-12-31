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
        var obj=(GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path));
        var anim=obj.GetComponentInChildren<Animator>();
        if (!anim || !anim.avatar || !anim.avatar.isValid || !anim.isHuman) throw new InvalidDataException("C4 humanoid import failed");
        anim.applyRootMotion=false;
        anim.runtimeAnimatorController=AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>("Assets/Art/Characters/Protagonist/Protagonist.controller");
        var shader=AssetDatabase.LoadAssetAtPath<Shader>(Folder+"C4Ink.shader");
        if (!shader || ShaderUtil.ShaderHasError(shader)) throw new InvalidDataException("C4 shader missing or invalid");
        var mat=AssetDatabase.LoadAssetAtPath<Material>(Folder+"Ink.mat");
        if(!mat){mat=new Material(shader);AssetDatabase.CreateAsset(mat,Folder+"Ink.mat");}
        var skin=obj.GetComponentInChildren<SkinnedMeshRenderer>();
        skin.sharedMaterial=mat;
        var mesh=new Mesh();
        skin.BakeMesh(mesh);
        Debug.Log($"C4Body {mesh.bounds} height={skin.bounds.size.y} vertex={mesh.vertexCount} tris={mesh.triangles.Length/3} colors={mesh.colors.Length} hips={anim.GetBoneTransform(HumanBodyBones.Hips).position} eyes={anim.GetBoneTransform(HumanBodyBones.Head).position} left={anim.GetBoneTransform(HumanBodyBones.LeftHand).position}");
        Object.DestroyImmediate(mesh);
        var root=new GameObject("C4Hero");
        obj.transform.SetParent(root.transform,false);
        // Calibrated in motion. Imported bounding box includes animation padding.
        obj.transform.localScale=Vector3.one*1.065f;
        obj.transform.localPosition=Vector3.up*.032f;
        PrefabUtility.SaveAsPrefabAsset(root,"Assets/Runtime/Blockout/Resources/C4Hero.prefab");
        Object.DestroyImmediate(root);
        AssetDatabase.SaveAssets();
    }
}
