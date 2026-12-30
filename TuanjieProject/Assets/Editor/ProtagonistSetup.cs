using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

public static class ProtagonistSetup
{
    const string Root = "Assets/Art/Characters/Protagonist";
    const string StaticPath = Root + "/Protagonist.fbx";
    const string RigPath = Root + "/Protagonist_Rigged.fbx";
    const string WalkPath = Root + "/Protagonist_Walk.anim";
    const string TexDir = Root + "/Textures";
    const string MatPath = Root + "/Protagonist.mat";
    const string CtrlPath = Root + "/Protagonist.controller";
    const string PrefabPath = Root + "/Protagonist.prefab";
    const string RuntimePrefabPath = "Assets/Runtime/Blockout/Resources/Protagonist.prefab";
    const float TargetHeight = 1.70f;

    [MenuItem("NewLife/Art/配置主角模型（材质与预制体）")]
    public static void Setup()
    {
        if (AssetDatabase.LoadAssetAtPath<GameObject>(RigPath) == null)
        {
            EditorUtility.DisplayDialog("主角模型", "未找到 " + RigPath + "，请等待资源导入后重试。", "好");
            return;
        }
        ConfigureTexture("Protagonist_Diffuse.png", TextureImporterType.Default, true);
        ConfigureTexture("Protagonist_Normal.png", TextureImporterType.NormalMap, false);
        ConfigureTexture("Protagonist_Metallic.png", TextureImporterType.Default, false);
        ConfigureTexture("Protagonist_Roughness.png", TextureImporterType.Default, false);
        ConfigureTexture("Protagonist_MetallicSmoothness.png", TextureImporterType.Default, false);

        var rig = ConfigureRig();
        var controller = ConfigureController(rig);
        var mat = ConfigureMaterial();
        ConfigurePrefab(rig, controller, mat);
        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();
        Selection.activeObject = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
        EditorGUIUtility.PingObject(Selection.activeObject);
    }

    static void ConfigureTexture(string fileName, TextureImporterType type, bool srgb)
    {
        var tex = AssetImporter.GetAtPath(TexDir + "/" + fileName) as TextureImporter;
        if (tex == null) return;
        tex.textureType = type;
        tex.sRGBTexture = srgb;
        tex.wrapMode = TextureWrapMode.Clamp;
        tex.maxTextureSize = 2048;
        tex.alphaIsTransparency = false;
        tex.SaveAndReimport();
    }

    static (AnimationClip idle, AnimationClip walk, AnimationClip run) ConfigureRig()
    {
        var importer = (ModelImporter)AssetImporter.GetAtPath(RigPath);
        importer.animationType = ModelImporterAnimationType.Human;
        importer.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
        importer.importAnimation = true;
        importer.materialImportMode = ModelImporterMaterialImportMode.None;
        importer.importNormals = ModelImporterNormals.Import;
        importer.importTangents = ModelImporterTangents.CalculateMikk;
        importer.SaveAndReimport();

        importer = (ModelImporter)AssetImporter.GetAtPath(RigPath);
        var clips = importer.defaultClipAnimations;
        foreach (var clip in clips)
        {
            var name = clip.name.ToLowerInvariant();
            if (name.Contains("idle")) clip.name = "Idle";
            else if (name.Contains("walk")) clip.name = "Walk";
            else if (name.Contains("run")) clip.name = "Run";
            clip.loopTime = true;
            // Keep XZ root motion separate so applyRootMotion=false keeps walk in place,
            // while the feet still land and push off naturally.
            clip.lockRootPositionXZ = false;
            clip.lockRootHeightY = true;
            clip.lockRootRotation = true;
        }
        importer.clipAnimations = clips;
        importer.SaveAndReimport();

        var all = AssetDatabase.LoadAllAssetsAtPath(RigPath).OfType<AnimationClip>().ToArray();
        // Walk uses a separately authored clip with a natural, head-up posture.
        var walk = AssetDatabase.LoadAssetAtPath<AnimationClip>(WalkPath);
        if (walk == null) walk = all.First(c => c.name == "Walk");
        return (all.First(c => c.name == "Idle"), walk, all.First(c => c.name == "Run"));
    }

    static AnimatorController ConfigureController((AnimationClip idle, AnimationClip walk, AnimationClip run) clips)
    {
        var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(CtrlPath);
        if (controller == null)
        {
            controller = AnimatorController.CreateAnimatorControllerAtPath(CtrlPath);
        }
        foreach (var parameter in controller.parameters.ToArray())
            controller.RemoveParameter(parameter);
        controller.AddParameter("Speed", AnimatorControllerParameterType.Float);

        var machine = controller.layers[0].stateMachine;
        foreach (var state in machine.states.ToArray())
            machine.RemoveState(state.state);
        var idle = machine.AddState("Idle", new Vector3(260, 0, 0));
        var walk = machine.AddState("Walk", new Vector3(520, -60, 0));
        var run = machine.AddState("Run", new Vector3(520, 60, 0));
        idle.motion = clips.idle;
        walk.motion = clips.walk;
        run.motion = clips.run;
        machine.defaultState = idle;

        AddTransition(idle, run, AnimatorConditionMode.Greater, 3.4f);
        AddTransition(idle, walk, AnimatorConditionMode.Greater, 0.05f);
        AddTransition(walk, run, AnimatorConditionMode.Greater, 3.4f);
        AddTransition(walk, idle, AnimatorConditionMode.Less, 0.05f);
        AddTransition(run, walk, AnimatorConditionMode.Less, 3.4f);
        AddTransition(run, idle, AnimatorConditionMode.Less, 0.05f);

        EditorUtility.SetDirty(controller);
        return controller;
    }

    static void AddTransition(AnimatorState from, AnimatorState to, AnimatorConditionMode mode, float threshold)
    {
        var transition = from.AddTransition(to);
        transition.hasExitTime = false;
        transition.hasFixedDuration = true;
        transition.duration = 0.12f;
        transition.AddCondition(mode, threshold, "Speed");
    }

    static Material ConfigureMaterial()
    {
        var mat = AssetDatabase.LoadAssetAtPath<Material>(MatPath);
        if (mat == null)
        {
            mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
            AssetDatabase.CreateAsset(mat, MatPath);
        }
        mat.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(TexDir + "/Protagonist_Diffuse.png"));
        mat.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>(TexDir + "/Protagonist_Normal.png"));
        mat.SetTexture("_MetallicGlossMap", AssetDatabase.LoadAssetAtPath<Texture2D>(TexDir + "/Protagonist_MetallicSmoothness.png"));
        mat.SetFloat("_WorkflowMode", 1f);
        mat.SetFloat("_SmoothnessTextureChannel", 0f);
        mat.SetFloat("_Metallic", 1f);
        mat.SetFloat("_Smoothness", 1f);
        mat.EnableKeyword("_NORMALMAP");
        mat.EnableKeyword("_METALLICSPECGLOSSMAP");
        EditorUtility.SetDirty(mat);
        return mat;
    }

    static void ConfigurePrefab((AnimationClip idle, AnimationClip walk, AnimationClip run) clips, AnimatorController controller, Material mat)
    {
        var rig = AssetDatabase.LoadAssetAtPath<GameObject>(RigPath);
        var root = new GameObject("Protagonist");
        var model = PrefabUtility.InstantiatePrefab(rig) as GameObject;
        model.name = "Model";
        model.transform.SetParent(root.transform, false);

        var smr = model.GetComponentInChildren<SkinnedMeshRenderer>();
        var animator = model.GetComponentInChildren<Animator>();
        if (animator != null)
        {
            animator.runtimeAnimatorController = controller;
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        }
        if (smr != null)
        {
            smr.sharedMaterials = Enumerable.Repeat(mat, Mathf.Max(1, smr.sharedMaterials.Length)).ToArray();
            smr.updateWhenOffscreen = true;
            var bounds = BakedBounds(smr);
            float height = bounds.max.y - bounds.min.y;
            if (height > 0.001f)
            {
                float scale = TargetHeight / height;
                var center = (bounds.min + bounds.max) * 0.5f;
                model.transform.localScale = Vector3.one * scale;
                model.transform.localPosition = new Vector3(-center.x * scale, -bounds.min.y * scale, -center.z * scale);
            }
        }
        PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
        Object.DestroyImmediate(root);

        var saved = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
        var copy = PrefabUtility.InstantiatePrefab(saved) as GameObject;
        var dir = Path.GetDirectoryName(RuntimePrefabPath);
        if (!Directory.Exists(dir)) Directory.CreateDirectory(dir);
        PrefabUtility.SaveAsPrefabAsset(copy, RuntimePrefabPath);
        Object.DestroyImmediate(copy);
    }

    // Bounds of the skinned mesh in its rest (bind) pose, in world space.
    static Bounds BakedBounds(SkinnedMeshRenderer smr)
    {
        var baked = new Mesh();
        try
        {
            smr.BakeMesh(baked, true);
            baked.RecalculateBounds();
            var local = baked.bounds;
            var toWorld = smr.transform.localToWorldMatrix;
            var min = Vector3.positiveInfinity;
            var max = Vector3.negativeInfinity;
            for (int i = 0; i < 8; i++)
            {
                var corner = local.center + Vector3.Scale(local.extents,
                    new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                var p = toWorld.MultiplyPoint3x4(corner);
                min = Vector3.Min(min, p);
                max = Vector3.Max(max, p);
            }
            return new Bounds((min + max) * 0.5f, max - min);
        }
        finally
        {
            Object.DestroyImmediate(baked);
        }
    }
}
