using UnityEngine;

namespace NewLife.Blockout
{
    internal sealed class WalkerModel
    {
        const int Hair=0x352f32, Skin=0xe7b28d, Jacket=0xffb42c, Pants=0x365068, Bag=0x1c374d;
        readonly Transform body;
        readonly Transform[] arms=new Transform[2], legs=new Transform[2];
        readonly Transform halo;
        float phase;

        public WalkerModel(Transform root,Material material)
        {
            body=new GameObject("黄外套").transform;
            body.SetParent(root,false);
            body.rotation=Quaternion.Euler(0,165,0);
            var m=new ModelParts(false);
            m.Round(0,1.44f,0,.425f,.452f,.432f,Skin,true);
            m.Round(0,1.575f,-.035f,.48f,.317f,.48f,Hair,true);
            m.Round(0,1.454f,-.122f,.439f,.334f,.288f,Hair,true);
            m.Box(0,.94f,0,.446f,.525f,.32f,Jacket);
            m.Round(0,1.17f,-.04f,.48f,.21f,.44f,0xe98121,true);
            m.Box(0,.935f,-.223f,.404f,.508f,.19f,Bag);
            m.Box(0,.84f,-.335f,.345f,.198f,.06f,Pants);
            m.Box(0,.895f,-.37f,.148f,.031f,.01f,Jacket);
            for(int i=0;i<2;i++)
            {
                float side=i*2-1;
                m.Box(side*.144f,1.068f,.154f,.057f,.32f,.04f,Pants);
                m.Box(side*.073f,1.445f,.2f,.033f,.044f,.027f,Hair);
                var arm=new ModelParts(false);
                arm.Round(0,-.17f,0,.16f,.44f,.184f,Jacket,true);
                arm.Round(0,-.40f,0,.113f,.15f,.14f,Skin,true);
                arms[i]=arm.Finish("袖",body,material);
                arms[i].localPosition=new Vector3(side*.27f,1.13f,0);
                var leg=new ModelParts(false);
                leg.Box(0,-.27f,0,.175f,.59f,.205f,Pants);
                leg.Box(0,-.585f,.044f,.185f,.135f,.29f,Hair);
                leg.Box(0,-.636f,.044f,.19f,.044f,.3f,0xfff4e1);
                legs[i]=leg.Finish("腿",body,material);
                legs[i].localPosition=new Vector3(side*.114f,.71f,0);
            }
            m.Finish("人物",body,material);
            m=new ModelParts(false);
            m.Ring(0,.076f,0,.46f,.035f,0xfff8d9);
            m.Ring(0,.075f,0,.497f,.017f,0xbd7821);
            halo=m.Finish("脚下定位圈",root,material);
        }

        public void Pose(Vector3 point, Vector3 delta, float dt)
        {
            float distance=delta.magnitude;
            if(distance>.00001f)
                body.rotation=Quaternion.Slerp(body.rotation,Quaternion.LookRotation(delta),1-Mathf.Exp(-18*dt));
            phase+=distance*3.7f;
            float stride=distance>.00001f ? Mathf.Sin(phase)*28:0;
            body.position=point+Vector3.up*(.037f+Mathf.Abs(stride)*.00125f);
            halo.position=point;
            for(int i=0;i<2;i++)
            {
                float angle=i==0?stride:-stride;
                legs[i].localRotation=Quaternion.Euler(angle,0,0);
                arms[i].localRotation=Quaternion.Euler(-angle*.65f,0,0);
            }
        }
    }
}
