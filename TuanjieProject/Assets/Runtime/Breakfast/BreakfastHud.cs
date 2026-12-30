using UnityEngine;
using UnityEngine.UI;
using UniFramework.Window;

namespace NewLife.Breakfast
{
    // The street handles clicks centrally so a menu click can never also set a destination.
    internal sealed class BreakfastHud
    {
        static readonly Color Ink = new Color32(28,61,59,255);
        static readonly Color Paper = new Color32(255,249,232,255);
        static readonly Color Accent = new Color32(173,65,37,255);
        static readonly Color Gold = new Color32(255,215,132,255);
        static readonly string[] Names = { "", "阿婆早点", "招工牌", "小圆桌" };
        readonly RectTransform root, panel, hint, confirm, close, balance;
        readonly Text money, title, detail, prompt, action;
        readonly Text[] tags = new Text[4];
        readonly Font font;
        readonly Camera cam;
        Page lastPage = (Page)(-1);
        int cash = -1, buns = -1;

        public BreakfastHud(Camera camera, Transform parent, Font face)
        {
            cam = camera;
            font = face;
            var go = new GameObject("首晨交互",typeof(RectTransform),typeof(Canvas),typeof(CanvasScaler));
            root = (RectTransform)go.transform;
            root.SetParent(parent,false);
            var canvas = go.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceCamera;
            canvas.worldCamera = camera;
            canvas.planeDistance = 1;
            var scaler = go.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1280,720);
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;

            balance = Box(root,"随身物品",168,-45,284,48,Ink,0,1);
            money = Label(balance,0,0,270,48,19,Paper);
            for (int i=1; i<tags.Length; ++i)
            {
                var tag = Box(root,Names[i],0,0,126,36,Ink);
                tags[i] = Label(tag,0,0,126,36,17,Paper);
                tags[i].text = Names[i];
                tag.gameObject.SetActive(false);
            }
            hint = Box(root,"操作提示",0,49,490,48,Ink,.5f,0);
            prompt = Label(hint,0,0,482,48,18,Paper);
            panel = Box(root,"对话",0,155,620,256,Paper,.5f,0);
            Box(panel,"上边线",0,125,620,6,Accent);
            title = Label(panel,0,74,550,44,27,Ink,TextAnchor.MiddleLeft);
            detail = Label(panel,0,4,550,85,20,Ink,TextAnchor.MiddleLeft);
            close = Box(panel,"离开",-151,-78,248,48,new Color32(227,229,210,255));
            Label(close,0,0,248,48,18,Ink).text = "Esc    离开";
            confirm = Box(panel,"确认",136,-78,278,48,Accent);
            action = Label(confirm,0,0,278,48,18,Paper);
            UniWindow.Initalize(root.gameObject);
            panel.gameObject.AddComponent<Canvas>();
            var window = panel.gameObject.AddComponent<BreakfastWindow>();
            window.Refresh = () => panel.gameObject.SetActive((int)lastPage > 0);
            UniWindow.OpenSceneWindow(window);
            panel.gameObject.SetActive(false);
            hint.gameObject.SetActive(false);
        }

        static RectTransform Box(RectTransform parent, string name, float x, float y,
            float w, float h, Color color, float ax=.5f, float ay=.5f)
        {
            var go = new GameObject(name,typeof(RectTransform),typeof(Image));
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent,false);
            rt.anchorMin = rt.anchorMax = new Vector2(ax,ay);
            rt.anchoredPosition = new Vector2(x,y);
            rt.sizeDelta = new Vector2(w,h);
            go.GetComponent<Image>().color = color;
            return rt;
        }

        Text Label(RectTransform parent, float x, float y, float w, float h, int size,
            Color color, TextAnchor alignment = TextAnchor.MiddleCenter)
        {
            var text = new GameObject("文字",typeof(RectTransform),typeof(Text)).GetComponent<Text>();
            text.rectTransform.SetParent(parent,false);
            text.rectTransform.anchoredPosition = new Vector2(x,y);
            text.rectTransform.sizeDelta = new Vector2(w,h);
            text.font = font;
            text.fontSize = size;
            text.color = color;
            text.alignment = alignment;
            return text;
        }

        public Spot TagAt(Vector2 mouse)
        {
            for(int i=1;i<tags.Length;i++)
                if(tags[i].isActiveAndEnabled && RectTransformUtility.RectangleContainsScreenPoint(
                    (RectTransform)tags[i].transform.parent,mouse,cam)) return (Spot)i;
            return Spot.None;
        }

        public bool OverStatus(Vector2 pixel) =>
            RectTransformUtility.RectangleContainsScreenPoint(balance,pixel,cam) ||
            RectTransformUtility.RectangleContainsScreenPoint(hint,pixel,cam);

        public bool CloseHit(Vector2 pixel) => RectTransformUtility.RectangleContainsScreenPoint(close,pixel,cam);
        public bool ConfirmHit(Vector2 pixel) => RectTransformUtility.RectangleContainsScreenPoint(confirm,pixel,cam);

        public void Refresh(BreakfastActions actions)
        {
            var data = actions.Session;
            if (cash != data.Cash || buns != data.Buns)
            {
                cash = data.Cash;
                buns = data.Buns;
                money.text = $"现金  {cash} 元      /      鲜肉包  × {buns}";
            }
            if (lastPage != data.Current)
            {
                lastPage = data.Current;
                panel.gameObject.SetActive(data.IsOpen);
                Describe(data);
            }
            hint.gameObject.SetActive(!data.IsOpen);
            if (!data.IsOpen)
            {
                var target = actions.Selected;
                prompt.text = actions.Pending!=Spot.None ? "正在前往" + Names[(int)actions.Pending] + "      Esc 取消" :
                    target!=Spot.None ? "E   " + Names[(int)target] + "       Tab 切换    ·    Alt 查看附近" :
                    "点击物件走近互动    ·    按住 Alt 查看附近";
            }

            for (int i=1; i<tags.Length; ++i)
            {
                Spot spot = (Spot)i;
                var tag = (RectTransform)tags[i].transform.parent;
                bool selected = spot == actions.Selected;
                bool visible = !data.IsOpen && (selected || spot == actions.Hovered ||
                                               actions.ShowAll || spot == actions.Pending);
                Vector3 v = cam.WorldToViewportPoint(BreakfastActions.Anchor(spot));
                visible &= v.z > 0 && v.x > .03f && v.x < .97f && v.y > .09f && v.y < .94f;
                tag.gameObject.SetActive(visible);
                if (!visible) continue;
                var size = root.rect.size;
                float x = (v.x-.5f)*size.x;
                float y = (v.y-.5f)*size.y + (i==1 ? 146 : i==2 ? 35 : -19);
                tag.anchoredPosition = new Vector2(Mathf.Clamp(x,70-size.x/2,size.x/2-70),
                    Mathf.Clamp(y,100-size.y/2,size.y/2-24));
                tags[i].color = selected ? Gold : Paper;
            }
        }

        void Describe(BreakfastSession data)
        {
            action.text = "Enter    知道了";
            switch (data.Current)
            {
                case Page.Offer:
                    title.text = "阿婆早点";
                    detail.text = $"“刚出笼的鲜肉包，{data.Price} 元一个。来一个吗？”\n" +
                        (data.CanConfirm ? $"买下后还剩 {data.Cash-data.Price} 元。" : "零钱不够，今天先逛逛吧。");
                    if (data.CanConfirm) action.text = "Enter    买一个";
                    break;
                case Page.Paid:
                    title.text = "鲜肉包已装好";
                    detail.text = $"付了 {data.Price} 元，还剩 {data.Cash} 元。\n可以带走，也可以去左手边的小圆桌吃。";
                    break;
                case Page.Hiring:
                    title.text = "阿婆早点   /   招早班帮手";
                    detail.text = "早上帮忙装袋、收桌，工钱当天结。\n有意的话，请到窗口找阿婆。";
                    break;
                case Page.Meal:
                    title.text = "窗边的小圆桌";
                    detail.text = data.CanConfirm ? "趁热吃一个鲜肉包？" : "桌边有空位。可以先去窗口买点吃的。";
                    if (data.CanConfirm) action.text = "Enter    吃一个";
                    break;
                case Page.Finished:
                    title.text = "吃完了";
                    detail.text = $"你擦了擦手，把纸袋收好。\n今天吃了 {data.Eaten} 个鲜肉包，手里还剩 {data.Buns} 个。";
                    break;
            }
        }
    }
}
