using UnityEngine;
using UnityEngine.AI;
using NewLife.Blockout;

namespace NewLife.Breakfast
{
    public sealed class BreakfastActions
    {
        public readonly BreakfastSession Session;
        public Spot Selected { get; private set; }
        public Spot Pending { get; private set; }
        public Spot Hovered { get; private set; }
        public bool ShowAll { get; private set; }

        readonly NanchuanWalk world;
        readonly StreetNavigation nav;
        readonly BreakfastHud hud;
        readonly Camera camera;
        // Match the current street model. Navigation ends in front of each object.
        static readonly Vector3[] Stops = {
            Vector3.zero, NanchuanWalk.Breakfast, new Vector3(5.38f,0,2.47f), new Vector3(1.98f,0,2.91f)
        };
        static readonly Bounds[] Hits = {
            new Bounds(),
            new Bounds(new Vector3(3,1.6f,4.8f), new Vector3(4.6f,3.2f,1.12f)),
            new Bounds(new Vector3(5.48f,.63f,3.65f), new Vector3(1.05f,1.26f,.5f)),
            new Bounds(new Vector3(.62f,.42f,2.98f), new Vector3(1.05f,.84f,2.1f))
        };
        public static Vector3 Approach(Spot spot) => Stops[(int)spot];
        public static Vector3 Anchor(Spot spot) => Hits[(int)spot].center;

        public BreakfastActions(NanchuanWalk world, Font font, Config.BreakfastItem item)
        {
            Session = new BreakfastSession(item.StartingCash,item.Price);
            this.world = world;
            nav = world.Navigation;
            camera = world.View;
            hud = new BreakfastHud(camera, world.transform, font);
        }

        static Spot Hit(Ray ray)
        {
            float depth = float.PositiveInfinity;
            Spot result = Spot.None;
            for (int i=1; i<Hits.Length; ++i)
                if (Hits[i].IntersectRay(ray, out var distance) && distance < depth)
                {
                    result = (Spot)i;
                    depth = distance;
                }
            return result;
        }

        bool InReach(Spot spot)
        {
            if (spot == Spot.None) return false;
            Vector3 goal = Approach(spot);
            goal.y = nav.Position.y;
            return (goal-nav.Position).sqrMagnitude <= 1.55f*1.55f &&
                   !NavMesh.Raycast(nav.Position,goal,out _,NavMesh.AllAreas);
        }

        Spot Nearest()
        {
            float best = float.PositiveInfinity;
            Spot result = Spot.None;
            for (int i=1; i<Stops.Length; ++i)
            {
                float distance = (Stops[i]-nav.Position).sqrMagnitude;
                if (distance < best && InReach((Spot)i))
                {
                    best = distance;
                    result = (Spot)i;
                }
            }
            return result;
        }

        public void SelectNext()
        {
            if (Session.IsOpen) return;
            for (int i=1; i<Stops.Length; ++i)
            {
                var candidate = (Spot)(((int)Selected+i-1)%(Stops.Length-1)+1);
                if (InReach(candidate)) { Selected = candidate; return; }
            }
        }

        public void Cancel()
        {
            Pending = Spot.None;
            nav.Cancel();
            Session.Close();
        }

        public bool Interact(Spot spot)
        {
            if (Session.IsOpen || spot == Spot.None) return false;
            Cancel();
            if (!InReach(spot))
            {
                if (!nav.Navigate(Approach(spot))) return false;
                Pending = spot;
                return true;
            }
            Selected = spot;
            Session.Open(spot);
            return true;
        }

        public void AfterMove(bool manual)
        {
            if (manual) Pending = Spot.None;
            if (Session.IsOpen) return;
            if (Pending != Spot.None && !nav.HasRoute)
            {
                var target = Pending;
                Pending = Spot.None;
                if (InReach(target)) Interact(target);
            }
            if (manual || nav.HasRoute || !InReach(Selected)) Selected = Nearest();
        }

        public void Draw() => hud.Refresh(this);

        Spot TargetAt(Vector2 mouse)
        {
            var tag = hud.TagAt(mouse);
            return tag == Spot.None ? Hit(camera.ScreenPointToRay(mouse)) : tag;
        }

        void ConfirmOrClose()
        {
            if (Session.CanConfirm) Session.Confirm();
            else Cancel();
        }

        public void Press(Vector2 mouse)
        {
            if (Session.IsOpen)
            {
                if (hud.CloseHit(mouse)) Cancel();
                else if (hud.ConfirmHit(mouse)) ConfirmOrClose();
                return;
            }
            if (hud.OverStatus(mouse)) return;
            var target = TargetAt(mouse);
            Cancel();
            if (target == Spot.None) world.Click(camera.ScreenPointToRay(mouse));
            else if (!Interact(target)) world.Warn("这里无法到达",Approach(target));
        }

        // Consume dialog input before the street can see it. Preserve the global pause state.
        public bool ReadInput(bool manual)
        {
            var mouse = Input.mousePosition;
            bool click = Input.GetMouseButtonDown(0);
            bool cancel = Input.GetMouseButtonDown(1) || Input.GetKeyDown(KeyCode.Escape);
            if (Session.IsOpen)
            {
                if (cancel) Cancel();
                else if (click) Press(mouse);
                else if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter))
                    ConfirmOrClose();
                return true;
            }
            Hovered = TargetAt(mouse);
            ShowAll = Input.GetKey(KeyCode.LeftAlt) || Input.GetKey(KeyCode.RightAlt);
            if (cancel) Cancel();
            else if (Input.GetKeyDown(KeyCode.Tab)) SelectNext();
            else if (!manual && Input.GetKeyDown(KeyCode.E)) Interact(Selected);
            else if (!manual && click) Press(mouse);
            return Session.IsOpen;
        }
    }
}
