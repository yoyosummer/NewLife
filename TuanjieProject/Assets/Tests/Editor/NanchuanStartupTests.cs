using System.Collections;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace NewLife.Tests
{
    public class NanchuanStartupTests
    {
        [UnityTest]
        public IEnumerator EntrySceneLoadsWithOrthographicCameraAndPipeline()
        {
            const string entry = "Assets/Scenes/Nanchuan.unity";
            Assert.AreEqual(entry, SceneUtility.GetScenePathByBuildIndex(0));
            Assert.AreEqual("失业以后", PlayerSettings.productName);
            Assert.AreEqual(ColorSpace.Linear, PlayerSettings.colorSpace);
            Assert.IsNotNull(GraphicsSettings.defaultRenderPipeline);
            Assert.AreEqual("NewLifeURP", GraphicsSettings.defaultRenderPipeline.name);

            yield return new EnterPlayMode();
            yield return SceneManager.LoadSceneAsync(0, LoadSceneMode.Single);
            yield return null;

            Assert.AreEqual(entry, SceneManager.GetActiveScene().path);
            var morning = GameObject.Find("南川路 · 清晨");
            Assert.IsNotNull(morning);
            foreach (string part in new[] { "Shopfronts", "StreetLife", "香樟", "蒸汽" })
            {
                var item = morning.transform.Find(part);
                Assert.IsNotNull(item,part);
                Assert.Greater(item.GetComponent<MeshFilter>().sharedMesh.vertexCount, 0);
                var surface = item.GetComponent<MeshRenderer>().sharedMaterial;
                Assert.IsTrue(surface.shader.isSupported);
                if (part == "Shopfronts") Assert.AreEqual(2048,surface.mainTexture.width);
            }
            Assert.IsNotNull(Camera.main);
            Assert.IsTrue(Camera.main.orthographic);
            Assert.IsNotNull(Object.FindObjectOfType<Light>());
            Assert.IsNotNull(GraphicsSettings.currentRenderPipeline);
            if (SystemInfo.graphicsDeviceType != GraphicsDeviceType.Null)
                VerifyFrame(Camera.main);

            yield return new ExitPlayMode();
        }

        // Batch mode has no visible Game view to request the first frame.
        private static void VerifyFrame(Camera camera)
        {
            var target = RenderTexture.GetTemporary(320, 180, 24);
            var previous = camera.targetTexture;
            bool rendered = false;
            void OnRendered(ScriptableRenderContext context, Camera current)
            {
                if (current == camera) rendered = true;
            }
            RenderPipelineManager.endCameraRendering += OnRendered;
            try
            {
                camera.targetTexture = target;
                camera.Render();
                Assert.IsNotNull(RenderPipelineManager.currentPipeline);
                Assert.IsTrue(rendered, "The scene camera did not finish rendering.");
            }
            finally
            {
                RenderPipelineManager.endCameraRendering -= OnRendered;
                camera.targetTexture = previous;
                RenderTexture.ReleaseTemporary(target);
            }
        }
    }
}
