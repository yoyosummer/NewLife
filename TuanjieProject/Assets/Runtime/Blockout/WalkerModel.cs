using UnityEngine;

namespace NewLife.Blockout
{
    // Rigged protagonist prefab plus the ground halo. Movement speed drives the locomotion state.
    internal sealed class WalkerModel
    {
        // Ground speed of one authored cycle; keeps footfalls in step with the street speed.
        const float WalkCycleSpeed=1.56f, RunCycleSpeed=3.2f;
        static readonly int Speed=Animator.StringToHash("Speed");
        readonly Transform body, halo;
        readonly Animator animator;

        public WalkerModel(Transform root,Material material,string resource="Protagonist")
        {
            var prefab=Resources.Load<GameObject>(resource);
            var figure=Object.Instantiate(prefab,root,false);
            figure.name="黄外套";
            body=figure.transform;
#if NEWLIFE_MORNING_PREVIEW
            body.rotation=Quaternion.Euler(0,-25,0);
#else
            body.rotation=Quaternion.Euler(0,165,0);
#endif
            animator=figure.GetComponentInChildren<Animator>();
            if(animator!=null)
            {
                animator.applyRootMotion=false;
                animator.cullingMode=AnimatorCullingMode.AlwaysAnimate;
            }
            var m=new ModelParts(false);
            m.Ring(0,.076f,0,.46f,.035f,0xfff8d9);
            m.Ring(0,.075f,0,.497f,.017f,0xbd7821);
            halo=m.Finish("脚下定位圈",root,material);
        }

        public void Pose(Vector3 point,Vector3 delta,float dt)
        {
            float distance=delta.magnitude;
            if(distance>.00001f)
                body.rotation=Quaternion.Slerp(body.rotation,Quaternion.LookRotation(delta),1-Mathf.Exp(-18*dt));
            body.position=point;
            halo.position=point;
            if(animator==null) return;
            float speed=dt>1e-5f?distance/dt:0f;
            animator.SetFloat(Speed,speed);
            animator.speed=speed>3.4f?Mathf.Clamp(speed/RunCycleSpeed,.5f,1.8f)
                :speed>.05f?Mathf.Clamp(speed/WalkCycleSpeed,.4f,1.6f):1f;
        }
    }
}
