using System.Collections.Generic;
using NewLife.Blockout;
using UnityEngine;

namespace NewLife.Rain
{
    public sealed class RainStreet : MonoBehaviour
    {
        public static readonly Vector3 Spawn = new Vector3(.31f,0,1.659f);
        public static readonly Quaternion Angle = Quaternion.Euler(18.5f,27,0);
        public static readonly Vector3 Pivot = Vector3.up*1.87f;
        public const float Width = 15.2f;
        public Camera view;
        public GameObject sale;
        public GameObject rain;
        public StreetNavigation Navigation { get; private set; }
        public bool Preview => sale.activeSelf;
        public bool InputEnabled { get; set; } = true;

        static readonly int Sale = Shader.PropertyToID("_RainSale");
        GameObject avatar;
        WalkerModel walker;
        Material marker;
        Transform target;
        float width, messageUntil;
        Vector3 pivot;
        bool invalid;

        public static List<Bounds> Footprints()
        {
            var boxes = new List<Bounds>();
            void Add(float x,float z,float w,float d) =>
                boxes.Add(new Bounds(new Vector3(x,1,z),new Vector3(w,3,d)));
            // Delimit just the pavement. Keep a continuous route in front of the queue.
            Add(0,-20.7f,82,38.5f);
            Add(0,22.5f,82,36);
            Add(-23.2f,0,33.6f,82);
            Add(24.6f,0,31.6f,82);
            Add(-4.6f,4.12f,3.22f,.85f);
            Add(-1.17f,4.25f,2.91f,.74f);
            Add(-1.96f,3.49f,.62f,.44f);
            Add(-.49f,3.54f,.62f,.44f);
            Add(-3,3.86f,.54f,.53f);
            Add(-6,3,.54f,.54f);
            Add(6.08f,2.55f,3.88f,.96f);
            Add(4.13f,1.74f,.4f,.78f);
            Add(7.94f,1.76f,.14f,.74f);
            Add(6.8f,4.4f,.28f,.64f);
            Add(4.72f,1,.35f,.31f);
            Add(5.73f,1.04f,.38f,.32f);
            Add(6.89f,1.1f,.37f,.32f);
            Add(-6.2f,.79f,.4f,.32f);
            Add(2.49f,-.9f,.43f,.31f);
            foreach(var cat in FindObjectsOfType<RainCat>())
                if(cat!=null && cat.isActiveAndEnabled) boxes.Add(cat.Footprint);
            return boxes;
        }

        public void RebuildFootprints()
        {
            if(Navigation==null) return;
            Vector3? goal=Navigation.HasRoute ? (Vector3?)Navigation.Target : null;
            Navigation.Rebuild(Footprints());
            if(goal.HasValue) Navigation.Navigate(goal.Value);
        }

        void Awake()
        {
#if !UNITY_EDITOR
            Screen.SetResolution(1440,810,FullScreenMode.Windowed);
#endif
            marker = new Material(Resources.Load<Shader>("StreetStudy"));
            avatar = new GameObject("可操作主角");
            avatar.transform.SetParent(transform,false);
            walker = new WalkerModel(avatar.transform,marker,"C4Hero");
            var counter = Resources.Load<Mesh>("C4Counter");
            sale.GetComponent<MeshFilter>().sharedMesh = counter;
            C4Offer.Attach(sale.transform,Spawn);
            var ring=new ModelParts(false);
            ring.Ring(0,.075f,0,.23f,.045f,0x60d9cd);
            target=ring.Finish("目的地",transform,marker);
            ResetWalk();
        }

        public void ResetWalk()
        {
            Navigation?.Dispose();
            Navigation=new StreetNavigation(Footprints(),Spawn);
            SetPreview(false);
            walker.Pose(Navigation.Position,Vector3.zero,0);
        }

        public void SetPreview(bool preview)
        {
            sale.SetActive(preview);
            avatar.SetActive(!preview);
            Navigation.Cancel();
            target.gameObject.SetActive(false);
            Shader.SetGlobalFloat(Sale,preview ? 1 : 0);
            width=Width;
            invalid=false;
            pivot=preview ? Pivot : Follow();
            Frame();
        }

        Vector3 Follow()
        {
            Vector3 offset=Navigation.Position-Spawn;
            return Pivot+new Vector3(Mathf.Clamp(offset.x,-4,5.4f),0,Mathf.Clamp(offset.z,-1.4f,1.7f));
        }

        void Frame()
        {
            view.orthographicSize=width/(2*Mathf.Min(view.aspect,2.05f));
            view.transform.SetPositionAndRotation(pivot-Angle*Vector3.forward*38,Angle);
        }

        void Update()
        {
            if (!InputEnabled || Time.timeScale<=0) return;
            if (Input.GetKeyDown(KeyCode.R)) { ResetWalk(); return; }
            if (Input.GetKeyDown(KeyCode.Tab)) SetPreview(!Preview);
            if (Input.GetKeyDown(KeyCode.T)) rain.SetActive(!rain.activeSelf);
            if (!Preview)
            {
                if (Input.GetMouseButtonDown(1) || Input.GetKeyDown(KeyCode.Escape)) Navigation.Cancel();
                if (Input.GetMouseButtonDown(0))
                {
                    var ray=view.ScreenPointToRay(Input.mousePosition);
                    var ground=new Plane(Vector3.up,Navigation.Position);
                    invalid=!ground.Raycast(ray,out float t) || !Navigation.Navigate(ray.GetPoint(t));
                    messageUntil=Time.unscaledTime+.9f;
                }
            }
            float Axis(KeyCode a,KeyCode b)=>(Input.GetKey(a)?1:0)-(Input.GetKey(b)?1:0);
            Tick(new Vector2(Axis(KeyCode.D,KeyCode.A),Axis(KeyCode.W,KeyCode.S)),
                Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift),Input.mouseScrollDelta.y,Time.deltaTime);
        }

        public void Tick(Vector2 keys,bool run,float zoom,float dt)
        {
            width=Mathf.Clamp(width-zoom,9f,18.4f);
            if (!Preview)
            {
                var start=Navigation.Position;
                var direction=(Angle*Vector3.right)*keys.x+Vector3.ProjectOnPlane(Angle*Vector3.forward,Vector3.up).normalized*keys.y;
                Navigation.Step(direction,run,dt);
                walker.Pose(Navigation.Position,Navigation.Position-start,dt);
                target.gameObject.SetActive(Navigation.HasRoute);
                target.position=Navigation.Target;
                pivot=Vector3.Lerp(pivot,Follow(),1-Mathf.Exp(-9*dt));
            }
            Frame();
        }

        void OnGUI()
        {
            if (invalid && Time.unscaledTime<messageUntil)
                GUI.Box(new Rect(Screen.width/2-46,Screen.height-52,92,28),"×");
        }

        void OnDestroy()
        {
            Navigation?.Dispose();
            if (marker) Destroy(marker);
            Shader.SetGlobalFloat(Sale,0);
        }
    }
}
