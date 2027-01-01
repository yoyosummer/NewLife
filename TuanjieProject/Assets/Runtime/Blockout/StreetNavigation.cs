using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace NewLife.Blockout
{
    // Footprints, not decorative meshes, define both walking and click navigation.
    public sealed class StreetNavigation : IDisposable
    {
        NavMeshData data;
        NavMeshDataInstance instance;
        readonly NavMeshPath path = new NavMeshPath();
        Vector3[] corners = Array.Empty<Vector3>();
        int next;

        public const float Walk = 2.5f, Run = 4.5f;
        public Vector3 Position { get; private set; }
        public bool HasRoute => next < corners.Length;
        public Vector3 Target => HasRoute ? corners[corners.Length - 1] : Position;
        public bool Blocked { get; private set; }
        public float Distance { get; private set; }

        public StreetNavigation(List<Bounds> obstacles, Vector3 spawn)
        {
            Build(obstacles);
            if (!NavMesh.SamplePosition(spawn, out var hit, .25f, NavMesh.AllAreas))
            {
                Dispose();
                throw new InvalidOperationException("Home entrance is not walkable.");
            }
            Position = hit.position;
        }

        void Build(List<Bounds> obstacles)
        {
            var settings = NavMesh.GetSettingsByIndex(0);
            settings.agentRadius = .32f;
            settings.agentHeight = 1.7f;
            settings.overrideVoxelSize = true;
            settings.voxelSize = .095f;
            var sources = new List<NavMeshBuildSource> {
                new NavMeshBuildSource {
                    shape = NavMeshBuildSourceShape.Box,
                    transform = Matrix4x4.Translate(Vector3.down * .1f),
                    size = new Vector3(80, .2f, 80)
                }
            };
            foreach (var box in obstacles)
                sources.Add(new NavMeshBuildSource {
                    shape = NavMeshBuildSourceShape.ModifierBox, area = NavMesh.GetAreaFromName("Not Walkable"),
                    transform = Matrix4x4.Translate(box.center), size = box.size
                });
            data = NavMeshBuilder.BuildNavMeshData(settings, sources,
                new Bounds(Vector3.zero, new Vector3(82, 6, 82)), Vector3.zero, Quaternion.identity);
            if (!data) throw new InvalidOperationException("Failed to bake Nanchuan walkable surface.");
            instance = NavMesh.AddNavMeshData(data);
        }

        /// <summary>用新的障碍列表重建可行走面（橘猫等动态 Footprints）。</summary>
        public void Rebuild(List<Bounds> obstacles)
        {
            if (instance.valid) instance.Remove();
            if (data) UnityEngine.Object.Destroy(data);
            data = null;
            instance = default;
            Build(obstacles);
            Cancel();
            if (NavMesh.SamplePosition(Position, out var hit, .5f, NavMesh.AllAreas))
                Position = hit.position;
        }

        public void Dispose()
        {
            if (instance.valid) instance.Remove();
            if (data) UnityEngine.Object.Destroy(data);
            data = null;
            instance = default;
        }

        public void Cancel() => next = corners.Length;

        public bool Navigate(Vector3 goal)
        {
            Cancel();
            Blocked = true;
            if (!NavMesh.SamplePosition(goal, out var hit, .38f, NavMesh.AllAreas) ||
                !NavMesh.CalculatePath(Position, hit.position, NavMesh.AllAreas, path) ||
                path.status != NavMeshPathStatus.PathComplete) return false;
            corners = path.corners;
            next = Mathf.Min(1, corners.Length);
            Blocked = false;
            return true;
        }

        public void Step(Vector3 manual, bool sprint, float seconds)
        {
            Blocked = false;
            var remaining = (sprint ? Run : Walk) * seconds;
            if (manual.sqrMagnitude > .001f)
            {
                Cancel();
                Vector3 delta = manual.normalized * remaining;
                var start = Position;
                if (NavMesh.Raycast(start, start + delta, out var wall, NavMesh.AllAreas))
                {
                    // Project the unused part onto the wall to let diagonal input slide along it.
                    var reach = Mathf.Max(0, wall.distance - .005f);
                    var approach = delta.normalized * reach;
                    MoveTo(start + approach);
                    var slide = Vector3.ProjectOnPlane(delta - approach, wall.normal);
                    slide.y = 0;
                    if (slide.sqrMagnitude > .000001f &&
                        !NavMesh.Raycast(Position, Position + slide, out _, NavMesh.AllAreas))
                        MoveTo(Position + slide);
                    Blocked = (Position - start).sqrMagnitude < delta.sqrMagnitude * .02f;
                }
                else MoveTo(start + delta);
                return;
            }

            // Follow each segment exactly, including corners crossed during a short frame hitch.
            while (remaining > 0 && HasRoute)
            {
                var dest = corners[next];
                var length = Vector3.Distance(Position, dest);
                if (length > remaining)
                {
                    MoveTo(Vector3.MoveTowards(Position, dest, remaining));
                    break;
                }
                MoveTo(dest);
                remaining -= length;
                next++;
            }
        }

        void MoveTo(Vector3 point)
        {
            Distance += Vector3.Distance(point, Position);
            Position = point;
        }
    }
}
