using UniFramework.Window;

namespace NewLife.Breakfast
{
    [Window(10, false)]
    public sealed class BreakfastWindow : UIWindow
    {
        internal System.Action Refresh;
        public override void OnCreate() { }
        public override void OnRefresh() => Refresh?.Invoke();
        public override void OnUpdate() { }
        public override void OnClosed() => Refresh = null;
    }
}
