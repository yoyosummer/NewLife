using System.Collections;
using Coffee.UIExtensions;
using NewLife.Breakfast;
using NUnit.Framework;
using UniFramework.Window;
using UniFramework.Event;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace NewLife.Tests
{
    public class MigrationTests
    {
        sealed class BreakfastChanged : IEventMessage { }

        [Test]
        public void EventSubscriptionCanBeReleased()
        {
            int count = 0;
            void Receive(IEventMessage _) => count++;
            UniEvent.AddListener<BreakfastChanged>(Receive);
            try { UniEvent.SendMessage(new BreakfastChanged()); }
            finally { UniEvent.RemoveListener<BreakfastChanged>(Receive); }
            UniEvent.SendMessage(new BreakfastChanged());
            Assert.AreEqual(1,count);
        }

        Config.Tables offline;
        void Loaded(Config.Tables tables) => offline = tables;

        [UnityTest]
        public IEnumerator OfflineBundleMatchesLubanAndSceneWindow()
        {
            yield return new EnterPlayMode();
            yield return SceneManager.LoadSceneAsync(0);
            yield return null;
            Assert.IsTrue(UniWindow.HasWindow<BreakfastWindow>());
            var fx = new GameObject("ParticleTest",typeof(RectTransform),typeof(CanvasRenderer));
            fx.transform.SetParent(Object.FindObjectOfType<Canvas>().transform,false);
            Assert.IsTrue(fx.AddComponent<UIParticle>().isActiveAndEnabled);
            Object.Destroy(fx);
            offline = null;
            var loader = NewLifeContent.LoadOffline(Loaded);
            while (loader.MoveNext())
            {
                var op = (YooAsset.AsyncOperationBase)loader.Current;
                while (!op.IsDone) yield return null;
            }
            Assert.IsNotNull(offline);
            var expected = NewLifeContent.EditorTables().TbBreakfast.Get(1);
            Assert.AreEqual(expected.Price,offline.TbBreakfast.Get(1).Price);
            Assert.AreEqual(expected.StartingCash,offline.TbBreakfast.Get(1).StartingCash);
            yield return new ExitPlayMode();
        }
    }
}
