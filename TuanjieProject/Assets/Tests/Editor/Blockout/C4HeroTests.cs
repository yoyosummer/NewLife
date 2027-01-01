using System.Collections;
using System.IO;
using System.Linq;
using NewLife.Rain;
using NUnit.Framework;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace NewLife.Tests
{
    public class C4HeroTests
    {
        const string ScenePath = "Assets/Scenes/RainStreet.unity";
        [Test]
        public void RainStreetShowsPosedHeroBeforePlay()
        {
            var scene=SceneManager.GetSceneByPath(ScenePath);
            bool opened=!scene.isLoaded;
            if(opened) scene=EditorSceneManager.OpenScene(ScenePath,OpenSceneMode.Additive);
            try
            {
                var street=System.Array.Find(scene.GetRootGameObjects(),
                    o=>o.GetComponentInChildren<RainStreet>()!=null).GetComponentInChildren<RainStreet>();
                Assert.AreSame(Resources.Load<Mesh>("C4Counter"),street.sale.GetComponent<MeshFilter>().sharedMesh);
                var figures=street.sale.GetComponentsInChildren<Animator>(true);
                Assert.AreEqual(1,figures.Length);
                var actor=figures[0];
                Assert.IsFalse(actor.enabled);
                Assert.IsTrue(actor.gameObject.activeInHierarchy);
                Assert.Less(Vector3.Distance(actor.GetBoneTransform(HumanBodyBones.RightHand).position,C4Offer.Grip),.12f);
                Assert.Less(actor.GetBoneTransform(HumanBodyBones.LeftFoot).position.y,.22f);
            }
            finally { if(opened) EditorSceneManager.CloseScene(scene,true); }
        }

        [Test]
        public void PartsShareOneRigAndMaterial()
        {
            var prefab=Resources.Load<GameObject>("C4Hero");
            var rig=prefab.GetComponentsInChildren<Animator>(true).Single();
            var parts=prefab.GetComponentsInChildren<SkinnedMeshRenderer>(true);
            CollectionAssert.AreEquivalent(new[] {
                "FaceBase","NeckBase","Eyes","Brows","Mouth","Hair","Fringe",
                "Jacket","Hood","Backpack","Waist","SleeveL","SleeveR",
                "HandL","HandR","TrouserL","TrouserR","ShoeL","ShoeR"
            },parts.Select(p=>p.name));
            Assert.AreEqual(parts.Length,parts.Select(p=>p.sharedMesh).Distinct().Count());
            Assert.AreEqual(1,parts.Select(p=>p.sharedMaterial).Distinct().Count());
            Assert.AreEqual("NewLife/C4Ink",parts[0].sharedMaterial.shader.name);
            Assert.Less(parts.Sum(p=>(long)p.sharedMesh.GetIndexCount(0)/3),30000);
            foreach(var part in parts)
            {
                Assert.IsNotEmpty(part.bones,part.name);
                Assert.IsTrue(part.bones.All(b=>b && b.IsChildOf(rig.transform)),part.name);
                Assert.IsTrue(part.sharedMesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color),part.name);
            }
        }

        [UnityTest]
        public IEnumerator CheckRainHero()
        {
            yield return new EnterPlayMode();
            yield return EditorSceneManager.LoadSceneAsyncInPlayMode(ScenePath,new LoadSceneParameters(LoadSceneMode.Single));
            yield return null;
            var s=Object.FindObjectOfType<RainStreet>();
            s.InputEnabled=false;
            var hero=s.transform.Find("可操作主角/黄外套");
            var anim=hero.GetComponentInChildren<Animator>();
            Assert.IsTrue(anim.avatar.isValid && anim.isHuman);
            var parts=hero.GetComponentsInChildren<SkinnedMeshRenderer>();
            for(int i=0;i<4;i++) yield return null;
            bool capture=System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-heroCapture")>=0;
            Assert.IsTrue(anim.GetCurrentAnimatorStateInfo(0).IsName("Idle"));
            Assert.IsFalse(UnityEditor.ShaderUtil.ShaderHasError(parts[0].sharedMaterial.shader));
            Measure(s.view,parts,"Idle");
            bool graphics=SystemInfo.graphicsDeviceType!=UnityEngine.Rendering.GraphicsDeviceType.Null;
            int height=graphics?VisiblePixels(s,parts):0;
            if(capture)
            {
                Directory.CreateDirectory("Hero");
                Shot(s,"Default");
                Shot(s,"Small",720);
                s.Tick(Vector2.zero,false,10,0);
                Shot(s,"Near");
                var facing=hero.rotation;
                foreach(int yaw in new[]{207,117,27,297,162})
                {
                    hero.rotation=Quaternion.Euler(0,yaw,0);
                    Shot(s,"View"+yaw,1080,1.46f);
                }
                CaptureHead(s,hero,anim);
                hero.rotation=Quaternion.Euler(0,27,0);
                var pack=parts.Single(p=>p.name=="Backpack");
                pack.enabled=false;
                Shot(s,"WithoutBackpack",1080,1.46f);
                pack.enabled=true;
                hero.rotation=facing;
            }
            s.SetPreview(true);
            yield return null;
            Assert.AreEqual(1,s.sale.GetComponentsInChildren<Animator>(true).Length);
            var presenter=s.sale.GetComponentInChildren<Animator>();
            Assert.IsNotNull(presenter);
            var offered=presenter.GetComponentsInChildren<SkinnedMeshRenderer>();
            CollectionAssert.AreEquivalent(parts.Select(p=>p.sharedMesh),offered.Select(p=>p.sharedMesh));
            var hand=presenter.GetBoneTransform(HumanBodyBones.RightHand);
            Debug.Log("C4Grip "+hand.position);
            Assert.Less(Vector3.Distance(hand.position,new Vector3(.827f,1.186f,1.236f)),.12f);
            Assert.Less(presenter.GetBoneTransform(HumanBodyBones.LeftHand).position.y,1.05f);
            Assert.Less(s.sale.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0)/3,40000);
            if(capture)
            {
                Shot(s,"Sale");
                s.Tick(Vector2.zero,false,10,0);
                Shot(s,"Offer");
            }
            s.SetPreview(false);
            Assert.IsFalse(s.Preview);
            Assert.IsTrue(hero.gameObject.activeInHierarchy);
            var start=s.Navigation.Position;
            for(int i=0;i<48;i++)
            {
                bool run=i>=24;
                s.Tick(run?Vector2.left:Vector2.right,run,0,1f/30);
                anim.Update(1f/30);
                if(i==18 || i==42)
                {
                    string state=run?"Run":"Walk";
                    Assert.IsTrue(anim.GetCurrentAnimatorStateInfo(0).IsName(state),state);
                    if(capture){Measure(s.view,parts,state);Shot(s,state,1080,3.1f);}
                }
            }
            Assert.AreEqual(s.Navigation.Position,hero.position);
            Assert.Greater(Vector3.Distance(start,hero.position),.6f);
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-heroMovie")>=0)
            {
                Directory.CreateDirectory("Hero/Frames");
                int fps=Time.captureFramerate;
                Time.captureFramerate=24;
                try
                {
                    s.ResetWalk();
                    hero.rotation=Quaternion.Euler(0,165,0);
                    for(int i=0;i<18;i++){ s.Tick(Vector2.zero,false,0,1f/24); yield return null; }
                    for(int i=0;i<216;i++)
                    {
                        if (i==165) s.SetPreview(true);
                        Vector2 keys=Vector2.zero;
                        if(i>=25 && i<54)keys=new Vector2(.89f,.454f);
                        if(i>=60 && i<76)keys=Vector2.down;
                        if(i>=83 && i<108)keys=new Vector2(-.89f,-.454f);
                        if(i>=116 && i<136)keys=Vector2.up;
                        if(i>=142 && i<154)keys=new Vector2(.92f,-.38f);
                        s.Tick(keys,i>=83 && i<108,i<18?.31f:i>=165 && i<184?.32f:0,1f/24);
                        yield return null;
                        Shot(s,$"Frames/{i:0000}",720,0,false);
                    }
                }
                finally { Time.captureFramerate=fps; }
            }
            yield return new ExitPlayMode();
            if(graphics)Assert.That(height,Is.InRange(210,230));
        }

        // Compare two renders at the same time and zoom, leaving the ground halo in both.
        static int VisiblePixels(RainStreet s,SkinnedMeshRenderer[] parts)
        {
            var cam=s.view;
            var previous=RenderTexture.active;
            var rt=RenderTexture.GetTemporary(1920,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
            var tex=new Texture2D(320,360,TextureFormat.RGB24,false);
            Color32[] Capture()
            {
                cam.Render();
                RenderTexture.active=rt;
                tex.ReadPixels(new Rect(740,310,320,360),0,0);
                return tex.GetPixels32();
            }
            try
            {
                cam.targetTexture=rt;
                s.Tick(Vector2.zero,false,0,0);
                var a=Capture();
                foreach(var part in parts) part.enabled=false;
                var b=Capture();
                int min=360,max=-1;
                for(int y=0;y<360;y++)
                {
                    int count=0;
                    for(int x=0;x<320;x++)
                    {
                        int i=y*320+x;
                        if(Mathf.Abs(a[i].r-b[i].r)+Mathf.Abs(a[i].g-b[i].g)+Mathf.Abs(a[i].b-b[i].b)>60)count++;
                    }
                    if(count>=6){min=Mathf.Min(min,y);max=Mathf.Max(max,y);}
                }
                Debug.Log($"C4Visible {max-min+1} px, top={769-max}, bottom={769-min}");
                return max-min+1;
            }
            finally
            {
                foreach(var part in parts) part.enabled=true;
                cam.targetTexture=null;RenderTexture.active=previous;
                RenderTexture.ReleaseTemporary(rt);Object.DestroyImmediate(tex);
            }
        }

        static void Measure(Camera cam,SkinnedMeshRenderer[] parts,string label)
        {
            var m=new Mesh();
            float lo=100,hi=-100,bottom=100,top=-100;
            foreach(var skin in parts)
            {
                skin.BakeMesh(m,true);
                foreach(var v in m.vertices)
                {
                    var p=skin.transform.position + skin.transform.rotation*v;
                    float h=Vector3.Dot(p,cam.transform.up);
                    lo=Mathf.Min(lo,p.y);hi=Mathf.Max(hi,p.y);
                    bottom=Mathf.Min(bottom,h);top=Mathf.Max(top,h);
                }
            }
            Debug.Log($"C4Sample {label} bottom={lo:F4} top={hi:F4} projected={(top-bottom)*1080/8.55f:F2}");
            Object.DestroyImmediate(m);

        }

        // Review the face at the gameplay camera angle without foreground rain streaks.
        static void CaptureHead(RainStreet street,Transform hero,Animator animator)
        {
            var cam=street.view;
            var position=cam.transform.position;
            float size=cam.orthographicSize;
            var facing=hero.rotation;
            bool rain=street.rain.activeSelf;
            try
            {
                street.rain.SetActive(false);
                foreach(int yaw in new[]{207,162,117,252})
                {
                    hero.rotation=Quaternion.Euler(0,yaw,0);
                    var head=animator.GetBoneTransform(HumanBodyBones.Head);
                    cam.transform.position=head.position+Vector3.up*.115f-cam.transform.forward*20;
                    Shot(street,"Head"+yaw,540,.247f,false);
                }
            }
            finally
            {
                street.rain.SetActive(rain);
                hero.rotation=facing;
                cam.transform.position=position;
                cam.orthographicSize=size;
            }
        }

        static void Shot(RainStreet s,string label,int h=1080,float size=0,bool frame=true)
        {
            var cam=s.view;
            var old=RenderTexture.active;
            var target=RenderTexture.GetTemporary(h*16/9,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
            var image=new Texture2D(target.width,h,TextureFormat.RGB24,false);
            try
            {
                cam.targetTexture=target;
                if(frame)s.Tick(Vector2.zero,false,0,0);
                if(size>0)cam.orthographicSize=size;
                cam.Render();
                RenderTexture.active=target;
                image.ReadPixels(new Rect(0,0,target.width,h),0,0);
                File.WriteAllBytes("Hero/"+label+".jpg",image.EncodeToJPG(96));
            }
            finally
            {
                cam.targetTexture=null;
                RenderTexture.active=old;
                RenderTexture.ReleaseTemporary(target);
                Object.DestroyImmediate(image);
                if(frame)s.Tick(Vector2.zero,false,0,0);
            }
        }
    }
}
