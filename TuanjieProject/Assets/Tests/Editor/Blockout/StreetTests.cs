using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using UnityEngine.SceneManagement;
using NewLife.Blockout;

namespace NewLife.Tests
{
    public class StreetTests
    {
        const int Rate=30;
        const float Dt=1f/Rate;
        NanchuanWalk world;
        StreetNavigation nav;
        Camera cam;
        int frame;
        bool filming;
        int shot;
        readonly List<string> inputLog=new List<string>();
        bool capture, record;
        readonly List<Action> replay=new List<Action>();
        readonly List<string> elapsed=new List<string>();
        readonly System.Diagnostics.Stopwatch timer=new System.Diagnostics.Stopwatch();
        RenderTexture buffer;
        Texture2D image;
        readonly List<string> timings=new List<string>();

        [UnityTest]
        public IEnumerator StreetTraversal()
        {
            // Optional command-line evidence. Ordinary EditMode runs skip file I/O and pacing.
            replay.Clear();
            inputLog.Clear();
            timings.Clear();
            elapsed.Clear();
            frame=shot=0;
            filming=false;
            yield return new EnterPlayMode();
            yield return SceneManager.LoadSceneAsync(0);
            yield return null;
            world=UnityEngine.Object.FindObjectOfType<NanchuanWalk>();
            Assert.IsNotNull(world);
            Assert.AreEqual(1,UnityEngine.Object.FindObjectsOfType<NanchuanWalk>().Length);
            Assert.IsTrue(Shader.Find("NewLife/StreetStudy").isSupported);
            world.InputEnabled=false;
            nav=world.Navigation;
            cam=world.View;
            capture=Array.IndexOf(Environment.GetCommandLineArgs(),"-p01Capture")>=0;
            record=Array.IndexOf(Environment.GetCommandLineArgs(),"-p01Realtime")>=0;
            if(capture)
            {
                Directory.CreateDirectory("Shots");
                buffer=RenderTexture.GetTemporary(960,540,24);
                image=new Texture2D(960,540,TextureFormat.RGB24,false);
                cam.targetTexture=buffer;
            }
            try
            {
                var initial=cam.transform.rotation;
                for (int i=0;i<24;i++) Tick(Vector2.zero);
                Snapshot("Home");
                var start=nav.Position;
                Tick(Vector2.up);
                var delta=cam.transform.InverseTransformDirection(nav.Position-start);
                Assert.Greater(delta.y,0);
                Assert.AreEqual(0,delta.x,.0001f);
                Tick(Vector2.down);
                Tick(Vector2.one);
                Assert.AreEqual(StreetNavigation.Walk*Dt,Vector3.Distance(start,nav.Position),.001f);
                Tick(-Vector2.one);
                Tick(Vector2.left,true);
                Assert.AreEqual(StreetNavigation.Run*Dt,Vector3.Distance(start,nav.Position),.001f);
                Tick(Vector2.right,true);
                Snapshot("Spawn");

                DriveRoutes();
                record=false;
                Assert.Less(Quaternion.Angle(initial,cam.transform.rotation),.01f);
                Assert.IsFalse(Click(new Vector3(-13,0,22)));
                Assert.IsFalse(nav.HasRoute);
                Assert.AreEqual("这里无法到达",world.Feedback);
                for(int i=0;i<75;i++) Tick(Vector2.zero,false,4);
                Assert.AreEqual(NanchuanWalk.MinZoom,cam.orthographicSize,.002f);
                for(int i=0;i<75;i++) Tick(Vector2.zero,false,-4);
                Assert.AreEqual(NanchuanWalk.MaxZoom,cam.orthographicSize,.002f);
                Assert.Less(Quaternion.Angle(initial,cam.transform.rotation),.01f);
                Assert.IsFalse(nav.Navigate(new Vector3(50,0,0)));
                // Walk into the residential wall, then try to leave the block via an open lane.
                for(int i=0;i<20;i++) Tick(new Vector2(1,1),true);
                Assert.Less(nav.Position.z,19.1f);
                Assert.IsFalse(nav.Navigate(new Vector3(-16,0,12f)), "Tree trunk must block the destination");
                Assert.IsTrue(nav.Navigate(new Vector3(-14,0,12f)));
                Follow();
                for(int i=0;i<32;i++) Tick(Vector2.zero,false,i<16?1:0);
                ClickDrive(new Vector3(-13,0,4.1f));
                Settle();
                Snapshot("Canopy");
                ClickDrive(new Vector3(-17.1f,0,4.1f));
                Settle();
                Snapshot("Clear");
                Assert.IsTrue(nav.Navigate(new Vector3(-39,0,2f)));
                Follow();
                for(int i=0;i<40;i++) Tick(Vector2.left,true);
                Assert.GreaterOrEqual(nav.Position.x,-40);
                var screen=cam.WorldToViewportPoint(nav.Position);
                Assert.That(screen.x,Is.InRange(.01f,.99f));
                Assert.That(screen.y,Is.InRange(.01f,.99f));
                Debug.Log("[Walk] "+string.Join(" / ",timings));
                if(capture) { File.WriteAllLines("Shots/routes.txt",timings); File.WriteAllLines("Shots/inputs.txt",inputLog); }
            }
            finally
            {
                if(capture)
                {
                    cam.targetTexture=null;
                    RenderTexture.ReleaseTemporary(buffer);
                    UnityEngine.Object.Destroy(image);
                }
            }
            if (replay.Count>0)
            {
                yield return SceneManager.LoadSceneAsync(0);
                yield return null;
                world=UnityEngine.Object.FindObjectOfType<NanchuanWalk>();
                world.InputEnabled=false;
                cam=world.View;
                nav=world.Navigation;
                frame=0;
                var pace=System.Diagnostics.Stopwatch.StartNew();
                foreach(var action in replay)
                {
                    action();
                    while(pace.Elapsed.TotalSeconds < frame/(double)Rate) yield return null;
                }
                Directory.CreateDirectory("Shots");
                File.WriteAllLines("Shots/realtime.txt",elapsed);
            }
            yield return new ExitPlayMode();
        }

        void DriveRoutes()
        {
            Measure("Home - breakfast / WASD", () =>
            {
                KeysTo(-10,3);
                KeysTo(-2,1.65f);
                KeysTo(2,1.62f);
                KeysTo(3,3);
                Near(NanchuanWalk.Breakfast);
            });
            Settle();
            Snapshot("Breakfast");
            for(int i=0;i<40;i++) Tick(Vector2.zero,false,-2);
            ClickDrive(NanchuanWalk.Home);
            Settle();
            Snapshot("Far");
            Measure("Home - breakfast / Click",()=> ClickDrive(NanchuanWalk.Breakfast));
            for(int i=0;i<42;i++) Tick(Vector2.zero,false,i<8 ? 1:0);
            Snapshot("Medium");
            Measure("Breakfast - shop / crossing",()=>
            {
                ClickDrive(new Vector3(4,0,1));
                ClickDrive(NanchuanWalk.Store);
            });
            Settle();
            Snapshot("Store");
            Measure("Shop - east alley - home / switch",()=>
            {
                filming=true;
                Assert.IsTrue(Click(new Vector3(4,0,2)));
                for(int i=0;i<48;i++) Tick(Vector2.zero);
                Assert.IsTrue(nav.HasRoute);
                Tick(Vector2.up);
                Assert.IsFalse(nav.HasRoute);
                for(int i=0;i<8;i++) Tick(Vector2.up,false,1);
                KeysTo(4,2);
                KeysTo(8,2);
                KeysTo(14,2);
                KeysTo(14,16);
                KeysTo(-10,16);
                KeysTo(-13,17.5f);
                Near(NanchuanWalk.Home);
            });
            Settle();
            Snapshot("Returned");
            filming=false;
        }

        void Settle()
        {
            for(int i=0;i<20;i++) Tick(Vector2.zero);
        }

        void Measure(string name, Action action)
        {
            float before=nav.Distance;
            int start=frame;
            if(record) replay.Add(()=>timer.Restart());
            action();
            var goal=nav.Position;
            if(record) replay.Add(()=>
            {
                timer.Stop();
                Near(goal);
                elapsed.Add($"{name}  {timer.Elapsed.TotalSeconds:F3}s");
            });
            timings.Add($"{name}  {nav.Distance-before:F2}m / {frame-start} ticks / {(frame-start)*Dt:F2}s");
        }

        // Generate only the eight legal keyboard directions, never teleport or move the camera.
        void KeysTo(float x, float z)
        {
            int guard=720;
            var end=new Vector3(x,0,z);
            while(--guard>0)
            {
                Vector3 delta=end-nav.Position;
                delta.y=0;
                if(delta.magnitude<.075f) return;
                Vector3 forward=Vector3.ProjectOnPlane(cam.transform.forward,Vector3.up).normalized;
                var angle=Mathf.Atan2(Vector3.Dot(delta,forward),Vector3.Dot(delta,cam.transform.right));
                var step=Mathf.Round(angle/(Mathf.PI/4))*(Mathf.PI/4);
                Tick(new Vector2(Mathf.Round(Mathf.Cos(step)),Mathf.Round(Mathf.Sin(step))));
            }
            Assert.Fail($"Blocked at {nav.Position}, wanted {end}");
        }

        void ClickDrive(Vector3 goal)
        {
            Assert.IsTrue(Click(goal),goal.ToString());
            Follow();
            Near(goal);
        }

        void Near(Vector3 goal)
        {
            Assert.Less(Vector2.Distance(new Vector2(nav.Position.x,nav.Position.z),
                new Vector2(goal.x,goal.z)),.19f,nav.Position+" to "+goal);
        }

        void Follow()
        {
            int guard=3600;
            while(nav.HasRoute && --guard>0) Tick(Vector2.zero);
            Assert.Greater(guard,0);
        }

        bool Click(Vector3 point)
        {
            if(record) replay.Add(()=>Assert.IsTrue(Click(point)));
            point.y=nav.Position.y;
            if (record || filming)
            {
                Vector3 screen=cam.WorldToViewportPoint(point);
                Assert.That(screen.x,Is.InRange(0f,1f),point.ToString());
                Assert.That(screen.y,Is.InRange(0f,1f),point.ToString());
            }
            return world.Click(cam.ViewportPointToRay(cam.WorldToViewportPoint(point)));
        }

        void Tick(Vector2 keys,bool run=false,float wheel=0)
        {
            if(record) replay.Add(()=> {world.Tick(keys,run,wheel,Dt); ++frame;});
            world.Tick(keys,run,wheel,Dt);
            ++frame;
            if (capture && filming && frame%2==0)
            {
                Snapshot("walk"+shot.ToString("D4"));
                string label=(keys.y>0?"W":keys.y<0?"S":"")+(keys.x>0?"D":keys.x<0?"A":"");
                inputLog.Add(nav.HasRoute?"CLICK":label);
                shot++;
            }
        }

        void Snapshot(string name)
        {
            if(!capture) return;
            var prev=RenderTexture.active;
            cam.Render();
            RenderTexture.active=buffer;
            image.ReadPixels(new Rect(0,0,buffer.width,buffer.height),0,0);
            RenderTexture.active=prev;
            File.WriteAllBytes("Shots/"+name+".jpg",image.EncodeToJPG(92));
        }
    }
}
