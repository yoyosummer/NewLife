using System.Collections;
using System.IO;
using NewLife.Blockout;
using NewLife.Breakfast;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using UnityEngine.SceneManagement;

namespace NewLife.Tests
{
    public class BreakfastTests
    {
        [Test]
        public void QuoteAndNoticeAreOptional()
        {
            var day = new BreakfastSession(20,2);
            day.Open(Spot.Counter);
            day.Close();
            day.Open(Spot.Notice);
            Assert.IsFalse(day.Confirm());
            day.Close();
            day.Open(Spot.Table);
            Assert.IsFalse(day.Confirm());
            Assert.AreEqual(20,day.Cash);
            Assert.AreEqual(0,day.Eaten);
        }

        [Test]
        public void PaymentAndEatingCommitOnlyOnce()
        {
            var day = new BreakfastSession(2,2);
            day.Open(Spot.Counter);
            Assert.IsTrue(day.Confirm());
            Assert.IsFalse(day.Confirm());
            Assert.AreEqual(0,day.Cash);
            Assert.AreEqual(1,day.Buns);
            day.Close();
            day.Open(Spot.Counter);
            Assert.IsFalse(day.Confirm());
            day.Close();
            day.Open(Spot.Table);
            Assert.IsTrue(day.Confirm());
            Assert.IsFalse(day.Confirm());
            Assert.AreEqual(0,day.Buns);
            Assert.AreEqual(1,day.Eaten);
            Assert.AreEqual(0,day.Cash);
        }

        NanchuanWalk world;
        void Step(Vector2 input=default) => world.Tick(input,false,0,1f/30f);
        void Walk()
        {
            int limit=1200;
            while(world.Navigation.HasRoute && --limit>0) Step();
            Assert.Greater(limit,0);
            for(int i=0;i<20;i++) Step();
        }

        [UnityTest]
        public IEnumerator TwoVisitsWithAndWithoutPayment()
        {
            yield return new EnterPlayMode();
            yield return SceneManager.LoadSceneAsync(0);
            yield return null;
            world=Object.FindObjectOfType<NanchuanWalk>();
            world.InputEnabled=false;
            var choices=world.Actions;
            var session=choices.Session;
            var nav=world.Navigation;
            Assert.IsTrue(choices.Interact(Spot.Counter));
            Step(Vector2.down);
            Assert.AreEqual(Spot.None,choices.Pending);
            Assert.IsFalse(nav.HasRoute);
            Assert.IsFalse(session.IsOpen);
            Assert.IsTrue(choices.Interact(Spot.Counter));
            Assert.IsFalse(session.IsOpen);
            Walk();
            Assert.AreEqual(Page.Offer,session.Current);
            var position=nav.Position;
            Step(Vector2.up);
            Assert.AreEqual(position,nav.Position);
            choices.Cancel();
            Step();
            Assert.AreEqual(Spot.Counter,choices.Selected);
            choices.SelectNext();
            Assert.AreEqual(Spot.Table,choices.Selected);
            choices.Press(world.View.WorldToScreenPoint(BreakfastActions.Anchor(Spot.Notice)));
            Assert.AreEqual(Spot.Notice,choices.Pending);
            Walk();
            Assert.AreEqual(Page.Hiring,session.Current);
            choices.Cancel();
            Assert.IsTrue(nav.Navigate(NanchuanWalk.Home));
            Walk();
            Assert.AreEqual(20,session.Cash);
            Assert.Less(Vector3.Distance(nav.Position,NanchuanWalk.Home),.2f);

            Assert.IsTrue(choices.Interact(Spot.Counter));
            Walk();
            Assert.AreEqual(Page.Offer,session.Current);
            yield return null;
            Capture("Offer");
            // Check both the UI hit targets and the underlying purchase state.
            var button=world.transform.Find("首晨交互/对话/确认");
            var pixel=world.View.WorldToScreenPoint(button.position);
            choices.Press(Vector2.zero);
            Assert.AreEqual(Page.Offer,session.Current);
            choices.Press(pixel);
            Assert.AreEqual(Page.Paid,session.Current);
            Assert.IsFalse(nav.HasRoute);
            Step();
            Capture("Receipt");
            choices.Cancel();
            Step();
            Capture("Street");
            choices.Press(world.View.WorldToScreenPoint(BreakfastActions.Anchor(Spot.Table)));
            Walk();
            Assert.AreEqual(Page.Meal,session.Current);
            Assert.IsTrue(session.Confirm());
            choices.Cancel();
            Assert.IsTrue(nav.Navigate(NanchuanWalk.Home));
            Walk();
            Assert.Less(Vector3.Distance(nav.Position,NanchuanWalk.Home),.2f);
            Assert.IsFalse(session.IsOpen);
            Assert.AreEqual(18,session.Cash);
            Assert.AreEqual(0,session.Buns);
            Assert.AreEqual(1,session.Eaten);
            yield return new ExitPlayMode();
        }

        void Capture(string name)
        {
            if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-breakfastCapture")<0) return;
            var cam=world.View;
            var old=RenderTexture.active;
            var buffer=RenderTexture.GetTemporary(1280,720,24);
            var img=new Texture2D(1280,720,TextureFormat.RGB24,false);
            try
            {
                cam.targetTexture=buffer;
                Canvas.ForceUpdateCanvases();
                world.Actions.Draw();
                Canvas.ForceUpdateCanvases();
                cam.Render();
                RenderTexture.active=buffer;
                img.ReadPixels(new Rect(0,0,1280,720),0,0);
                Directory.CreateDirectory("Shots");
                File.WriteAllBytes("Shots/"+name+".jpg",img.EncodeToJPG(93));
            }
            finally
            {
                cam.targetTexture=null;
                RenderTexture.active=old;
                RenderTexture.ReleaseTemporary(buffer);
                Object.Destroy(img);
            }
        }
    }
}
