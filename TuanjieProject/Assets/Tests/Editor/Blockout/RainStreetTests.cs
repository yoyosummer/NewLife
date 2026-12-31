using System.Collections;
using System.IO;
using NewLife.Blockout;
using NewLife.Rain;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace NewLife.Tests
{
    public class RainStreetTests
    {
        const string Path = "Assets/Scenes/RainStreet.unity";

        [Test]
        public void RainAssetsAreSelfContained()
        {
            var dependencies=AssetDatabase.GetDependencies(Path);
            foreach(var item in new[] {"RainStreet.ncm","RainStreet.shader","RainVeil.shader","Rainfall.asset"})
                CollectionAssert.Contains(dependencies,"Assets/Art/Rain/"+item);
            foreach(var name in new[]{"RainStreet","RainVeil"})
            {
                var shader=Shader.Find("NewLife/"+name);
                Assert.IsNotNull(shader);
                Assert.IsFalse(ShaderUtil.ShaderHasError(shader));
            }
        }

        [UnityTest]
        public IEnumerator VisitCounterAndShelter()
        {
            yield return new EnterPlayMode();
            yield return EditorSceneManager.LoadSceneAsyncInPlayMode(Path,new LoadSceneParameters(LoadSceneMode.Single));
            yield return null;
            var street=Object.FindObjectOfType<RainStreet>();
            Assert.IsNotNull(street);
            street.InputEnabled=false;
            Assert.IsNull(Object.FindObjectOfType<NanchuanWalk>());
            Assert.IsFalse(street.Preview);
            Assert.IsTrue(street.view.orthographic);
            Assert.IsNotNull(street.sale.GetComponent<MeshRenderer>().sharedMaterial.mainTexture);
            for (int frame=0;frame<4;frame++) yield return null;
            Capture(street,"Walk");
            foreach(var goal in new[]{new Vector3(-1.24f,0,3.13f),new Vector3(-1.91f,0,2.65f),new Vector3(4.22f,0,.27f)})
            {
                Assert.IsTrue(street.Navigation.Navigate(goal),goal.ToString());
                for(int i=0;i<480 && street.Navigation.HasRoute;i++)
                    street.Tick(Vector2.zero,false,0,1f/30);
                Assert.Less(Vector3.Distance(street.Navigation.Position,goal),.28f);
            }
            Assert.IsFalse(street.Navigation.Navigate(new Vector3(2,0,-4)));
            street.ResetWalk();
            Assert.Less(Vector3.Distance(street.Navigation.Position,RainStreet.Spawn),.16f);
            street.SetPreview(true);
            Assert.IsTrue(street.Preview);
            Assert.IsFalse(street.transform.Find("可操作主角").gameObject.activeSelf);
            Capture(street,"Sale");
            street.Tick(Vector2.right,false,10,.1f);
            Capture(street,"Near");
            street.Tick(Vector2.right,false,-12,.1f);
            Capture(street,"Far");
            street.SetPreview(false);
            street.Tick(Vector2.right,false,0,.12f);
            Assert.Greater(street.Navigation.Distance,.2f);
            yield return new ExitPlayMode();
        }

        static void Capture(RainStreet street,string name)
        {
            if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-rainCapture")<0) return;
            var cam=street.view;
            var old=RenderTexture.active;
            var buffer=RenderTexture.GetTemporary(1600,900,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
            var image=new Texture2D(1600,900,TextureFormat.RGB24,false);
            try
            {
                cam.targetTexture=buffer;
                street.Tick(Vector2.zero,false,0,0);
                cam.Render();
                RenderTexture.active=buffer;
                image.ReadPixels(new Rect(0,0,1600,900),0,0);
                // The red fascia must be present, even with the sale group hidden.
                if(name=="Walk" || name=="Sale")
                {
                    int reds=0;
                    for(int x=280;x<635;x+=6)
                    for(int y=690;y<775;y+=6)
                    {
                        var c=image.GetPixel(x,y);
                        if(c.r>c.g*1.55f && c.r>.4f) reds++;
                    }
                    Assert.Greater(reds,50,"Missing breakfast storefront");
                }
                Directory.CreateDirectory("Shots");
                File.WriteAllBytes("Shots/"+name+".jpg",image.EncodeToJPG(95));
            }
            finally
            {
                cam.targetTexture=null;
                RenderTexture.active=old;
                RenderTexture.ReleaseTemporary(buffer);
                Object.Destroy(image);
            }
        }
    }
}
