using UnityEngine;
namespace NewLife.Rain
{
    // Pose the C4 rig against the original folded umbrella in the Tab diorama.
    public static class C4Offer
    {
        public static readonly Vector3 Grip = new Vector3(.827f,1.186f,1.236f);

        public static void Attach(Transform parent, Vector3 origin)
        {
            // Reuse the posed prefab saved in RainStreet. Older scenes have only the counter.
            var existing = parent.Find("C4 · 递伞");
            var figure = existing ? existing.gameObject :
                Object.Instantiate(Resources.Load<GameObject>("C4Hero"),parent,false);
            figure.name = "C4 · 递伞";
            figure.transform.SetPositionAndRotation(origin+new Vector3(.058f,.018f,-.045f),Quaternion.Euler(0,96,0));
            var anim = figure.GetComponentInChildren<Animator>();
            anim.enabled = true;
            anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            anim.Rebind();
            anim.Play("Idle",0,0);
            anim.Update(0);
            anim.enabled = false;
            // Set the free arm explicitly even on the first frame before the renderer is visible.
            var leftArm = anim.GetBoneTransform(HumanBodyBones.LeftUpperArm);
            var leftElbow = anim.GetBoneTransform(HumanBodyBones.LeftLowerArm);
            var leftWrist = anim.GetBoneTransform(HumanBodyBones.LeftHand);
            leftArm.rotation = Quaternion.FromToRotation(leftElbow.position-leftArm.position,
                new Vector3(-.09f,-1,.18f))*leftArm.rotation;
            leftElbow.rotation = Quaternion.FromToRotation(leftWrist.position-leftElbow.position,
                new Vector3(.43f,-1,.04f))*leftElbow.rotation;
            var head=anim.GetBoneTransform(HumanBodyBones.Head);
            head.rotation = Quaternion.Euler(-4,29,0)*head.rotation;
            var shoulder = anim.GetBoneTransform(HumanBodyBones.RightUpperArm);
            var elbow = anim.GetBoneTransform(HumanBodyBones.RightLowerArm);
            var wrist = anim.GetBoneTransform(HumanBodyBones.RightHand);
            var handDir = new Vector3(.91f,.34f,-.25f).normalized;
            var goal = Grip - handDir*.076f + new Vector3(.003f,0,-.048f);
            var delta = goal - shoulder.position;
            float a = Vector3.Distance(shoulder.position,elbow.position);
            float b = Vector3.Distance(elbow.position,wrist.position);
            float d = Mathf.Clamp(delta.magnitude,Mathf.Abs(a-b)+.001f,a+b-.001f);
            float along = (a*a + d*d - b*b)/(2*d);
            var bend = Vector3.ProjectOnPlane(new Vector3(0,-1,-.55f),delta).normalized;
            var hinge = shoulder.position + delta.normalized*along + bend*Mathf.Sqrt(Mathf.Max(0,a*a-along*along));
            shoulder.rotation = Quaternion.FromToRotation(elbow.position-shoulder.position,hinge-shoulder.position)*shoulder.rotation;
            elbow.rotation = Quaternion.FromToRotation(wrist.position-elbow.position,goal-elbow.position)*elbow.rotation;
            wrist.rotation = Quaternion.FromToRotation(wrist.position-elbow.position,handDir)*wrist.rotation;
        }
    }
}
