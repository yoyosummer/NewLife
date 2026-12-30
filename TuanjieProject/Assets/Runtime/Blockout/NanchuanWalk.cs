using UnityEngine;
using NewLife.Breakfast;
using UnityEngine.SceneManagement;

namespace NewLife.Blockout
{
    public sealed class NanchuanWalk : MonoBehaviour
    {
        public static readonly Vector3 Home = new Vector3(-13,0,17.5f);
        public static readonly Vector3 Breakfast = new Vector3(3,0,3);
        public static readonly Vector3 Store = new Vector3(4,0,-13.6f);
        public const float MinZoom=3.5f, MaxZoom=13.5f;
        static readonly int Focus=Shader.PropertyToID("_StreetFocus");

        public StreetNavigation Navigation { get; private set; }
        public BreakfastActions Actions { get; private set; }
        public Camera View { get; private set; }
        public bool InputEnabled { get; set; }=true;
        public string Feedback { get; private set; }
        float until;
        GUIStyle toast;
        Font font;
        Vector3 feedbackPoint;
        Material material;
        MorningStreet street;
        Transform destination, invalid;
        WalkerModel walker;
        float zoom;
        Vector3 pivot;
        Quaternion rotation;

        // Also handle tests loading Nanchuan after an empty scene. Do not modify the edited scene.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Subscribe()
        {
            SceneManager.sceneLoaded-=SceneLoaded;
            SceneManager.sceneLoaded+=SceneLoaded;
        }

        static void SceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (scene.path!="Assets/Scenes/Nanchuan.unity") return;
            foreach (var obj in scene.GetRootGameObjects())
                if (obj.GetComponent<NanchuanWalk>()) return;
            var root=new GameObject("南川路  /  首晨");
            SceneManager.MoveGameObjectToScene(root,scene);
            root.AddComponent<NanchuanWalk>();
        }

        void Awake()
        {
#if NEWLIFE_MORNING_PREVIEW
            var spawn=Breakfast;
            Screen.SetResolution(1440,810,FullScreenMode.Windowed);
#else
            var spawn=Home;
#endif
            View=Camera.main;
            rotation=View.transform.rotation;
            zoom=View.orthographicSize;
            var sun=FindObjectOfType<Light>();
            sun.transform.rotation=Quaternion.Euler(44,58,0);
            sun.color=new Color(1,.934f,.81f);
            sun.intensity=1.10f;
            sun.shadows=LightShadows.Soft;
            RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight=new Color(.73f,.76f,.81f);
            View.clearFlags=CameraClearFlags.SolidColor;
            View.backgroundColor=new Color(.71f,.79f,.8f);
            material=new Material(Resources.Load<Shader>("StreetStudy"));
            material.mainTexture=Resources.Load<Texture2D>("StreetSigns");
            street=new MorningStreet(transform);
            var layout=new NanchuanLayout(transform,material,street);
            var watch=System.Diagnostics.Stopwatch.StartNew();
            Navigation=new StreetNavigation(layout.Obstacles,spawn);
            Debug.Log("[Nanchuan] Surface built in "+watch.ElapsedMilliseconds+" ms");
            walker=new WalkerModel(transform,material);
            var ring=new ModelParts(false);
            ring.Ring(0,.08f,0,.32f,.065f,0x1faca1);
            destination=ring.Finish("点击目标",transform,material);
            var cross=new ModelParts(false);
            cross.Ring(0,.095f,0,.34f,.06f,0xe05d36);
            cross.Box(0,.10f,0,.48f,.03f,.08f,0xe05d36);
            invalid=cross.Finish("无法到达",transform,material);
            pivot=spawn+Vector3.up*.72f;
            font=Font.CreateDynamicFontFromOSFont(new[]{"PingFang SC","Heiti SC","Microsoft YaHei","Noto Sans CJK SC"},18);
#if UNITY_EDITOR
            StartMorning(NewLifeContent.EditorTables());
#else
            StartCoroutine(NewLifeContent.LoadOffline(StartMorning));
#endif
        }

        void StartMorning(Config.Tables tables)
        {
            Actions=new BreakfastActions(this,font,tables.TbBreakfast.Get(1));
            Tick(Vector2.zero,false,0,0);
        }

        void OnDestroy()
        {
            if (Actions != null) UniFramework.Window.UniWindow.Destroy();
            Navigation?.Dispose();
            if(material) Destroy(material);
            if(font) Destroy(font);
            street?.Dispose();
            Shader.SetGlobalVector(Focus,Vector4.zero);
        }

        void Update()
        {
            if(Actions==null || !InputEnabled || Time.timeScale<=0) return;
            bool Key(KeyCode k)=>Input.GetKey(k);
            var input=new Vector2((Key(KeyCode.D)?1:0)-(Key(KeyCode.A)?1:0),
                (Key(KeyCode.W)?1:0)-(Key(KeyCode.S)?1:0));
            if(Actions.ReadInput(input != Vector2.zero))
            {
                Tick(Vector2.zero,false,0,Time.deltaTime);
                return;
            }
            Tick(input, Key(KeyCode.LeftShift)||Key(KeyCode.RightShift),
                Input.mouseScrollDelta.y,Time.deltaTime);
        }

        public bool Click(Ray ray)
        {
            var ground=new Plane(Vector3.up,Navigation.Position);
            if(!ground.Raycast(ray,out float t)) return false;
            Vector3 point=ray.GetPoint(t);
            if (!Navigation.Navigate(point))
            {
                Warn("这里无法到达",point);
                return false;
            }
            until=0;
            return true;
        }

        internal void Warn(string text,Vector3 point)
        {
            Feedback=text;
            feedbackPoint=point;
            until=Time.unscaledTime+1.05f;
        }

        // Test replay and real input share the same update, independent of render frequency.
        public void Tick(Vector2 keys,bool run,float wheel,float dt)
        {
            if (Actions.Session.IsOpen) { keys=Vector2.zero; wheel=0; }
            var from=Navigation.Position;
            var input=(rotation*Vector3.right)*keys.x+
                Vector3.ProjectOnPlane(rotation*Vector3.forward,Vector3.up).normalized*keys.y;
            Navigation.Step(input,run,dt);
            Actions.AfterMove(keys!=Vector2.zero);
            var pos=Navigation.Position;
            if(Navigation.Blocked) Warn("前方有障碍",pos+input.normalized*.48f);
            destination.gameObject.SetActive(Navigation.HasRoute);
            destination.position=Navigation.Target;
            invalid.gameObject.SetActive(Time.unscaledTime<until);
            invalid.position=feedbackPoint;
            walker.Pose(pos,pos-from,dt);

            zoom=Mathf.Clamp(zoom-wheel*.5f,MinZoom,MaxZoom);
            View.orthographicSize=Mathf.Lerp(View.orthographicSize,zoom,1-Mathf.Exp(-13*dt));
            // Soft limit near map edges. Keep the pedestrian inside the viewport at any zoom.
            float inset=Mathf.Min(4,View.orthographicSize*Mathf.Min(1,View.aspect)*.58f);
            var goal=pos+Vector3.up*.72f;
            goal.x=Mathf.Clamp(goal.x,-40+inset,40-inset);
            goal.z=Mathf.Clamp(goal.z,-40+inset,40-inset);
            pivot=Vector3.Lerp(pivot,goal,1-Mathf.Exp(-10*dt));
            View.transform.SetPositionAndRotation(pivot-rotation*Vector3.forward*30,rotation);
            Shader.SetGlobalVector(Focus,new Vector4(pos.x,pos.y+.91f,pos.z,1));
            Actions.Draw();
        }

        void OnGUI()
        {
            if(Time.unscaledTime>=until) return;
            if (toast == null)
            {
                toast=new GUIStyle(GUI.skin.box) {font=font, fontSize=17, alignment=TextAnchor.MiddleCenter};
            }
            GUI.Box(new Rect(Screen.width/2f-78,Screen.height-76,156,34),Feedback,toast);
        }
    }
}
