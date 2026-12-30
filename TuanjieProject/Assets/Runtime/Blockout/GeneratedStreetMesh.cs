using UnityEngine;

namespace NewLife.Blockout
{
    // Only procedural geometry belongs to this scene. Imported meshes are shared across loads.
    internal sealed class GeneratedStreetMesh : MonoBehaviour
    {
        void OnDestroy()
        {
            var filter = GetComponent<MeshFilter>();
            if (filter && filter.sharedMesh) Destroy(filter.sharedMesh);
        }
    }
}
