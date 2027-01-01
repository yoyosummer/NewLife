using UnityEngine;

namespace NewLife.Rain
{
    /// <summary>阿婆早点木凳旁的橘猫：蜷卧待机，玩家靠近后醒来走到游荡点，稍停后回窝再睡；玩家离开后才会再次回应。</summary>
    public sealed class RainCat : MonoBehaviour
    {
        public RainStreet street;
        public float wakeRadius = 2.1f;
        public float moveSpeed = 0.30f;
        public Vector3 roamOffset = new Vector3(0.32f, 0f, -0.30f);
        public float restSeconds = 7.5f;
        public float cooldownSeconds = 3f;
        public float arriveDistance = 0.03f;
        public float footHalfX = 0.13f;
        public float footHalfZ = 0.16f;
        public float rebuildDistance = 0.12f;

        enum Phase { Sleep, GoingOut, Resting, Returning }
        static readonly int SpeedId = Animator.StringToHash("Speed");

        Phase phase = Phase.Sleep;
        Vector3 home, roam;
        Vector3 rebuiltAt;
        float timer;
        bool armed = true;
        Animator anim;

        /// <summary>给 StreetNavigation / Footprints 用的轴对齐占位盒（3m 高，与街道障碍同约定）。</summary>
        public Bounds Footprint
        {
            get
            {
                Vector3 p = transform.position;
                return new Bounds(new Vector3(p.x, 1f, p.z), new Vector3(footHalfX * 2f, 3f, footHalfZ * 2f));
            }
        }

        void Awake()
        {
            anim = GetComponentInChildren<Animator>();
            home = transform.position;
            roam = home + roamOffset;
            rebuiltAt = home;
        }

        void Update()
        {
            if (anim == null) return;
            if (street == null) street = FindObjectOfType<RainStreet>();
            if (street == null || street.Navigation == null) return;
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            Vector3 player = street.Navigation.Position;
            bool near = (player - transform.position).sqrMagnitude < wakeRadius * wakeRadius;

            switch (phase)
            {
                case Phase.Sleep:
                    if (!near) armed = true;
                    if (near && armed && Time.time >= timer)
                    {
                        anim.SetFloat(SpeedId, 1f);
                        armed = false;
                        phase = Phase.GoingOut;
                    }
                    break;
                case Phase.GoingOut:
                    if (MoveToward(roam, dt))
                    {
                        anim.SetFloat(SpeedId, 0f);
                        timer = Time.time + restSeconds;
                        phase = Phase.Resting;
                    }
                    break;
                case Phase.Resting:
                    if (Time.time >= timer)
                    {
                        anim.SetFloat(SpeedId, 1f);
                        phase = Phase.Returning;
                    }
                    break;
                case Phase.Returning:
                    if (MoveToward(home, dt))
                    {
                        anim.SetFloat(SpeedId, 0f);
                        timer = Time.time + cooldownSeconds;
                        phase = Phase.Sleep;
                    }
                    break;
            }
        }

        bool MoveToward(Vector3 target, float dt)
        {
            // 等 Animator 真正进入 Walk 再位移，避免起身动画期间滑动。
            if (!anim.GetCurrentAnimatorStateInfo(0).IsName("Walk")) return false;

            Vector3 d = target - transform.position;
            d.y = 0f;
            float dist = d.magnitude;
            if (dist < arriveDistance) return true;
            Vector3 dir = d / dist;
            transform.position += dir * Mathf.Min(moveSpeed * dt, dist);
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(dir), 1f - Mathf.Exp(-10f * dt));

            if ((transform.position - rebuiltAt).sqrMagnitude >= rebuildDistance * rebuildDistance)
                RefreshFootprint();
            return false;
        }

        void RefreshFootprint()
        {
            rebuiltAt = transform.position;
            if (street != null) street.RebuildFootprints();
        }
    }
}
