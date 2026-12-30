using System;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace NewLife.Blockout
{
    // Static geometry is imported once, including shop signs. Never destroy shared mesh assets on unload.
    internal sealed class MorningStreet : IDisposable
    {
        readonly Transform root;
        readonly Material street, steam;
        readonly Mesh tree, balcony, market;

        public MorningStreet(Transform parent)
        {
            root = new GameObject("南川路 · 清晨").transform;
            root.SetParent(parent, false);
            street = new Material(Resources.Load<Shader>("MorningStreet"));
            steam = new Material(Resources.Load<Shader>("MorningSteam"));
            var storefronts = Resources.Load<Mesh>("Morning");
            foreach (var asset in Resources.LoadAll("Morning"))
            {
                if (asset is Texture2D atlas) street.mainTexture = atlas;
                if (!(asset is Mesh mesh)) continue;
                if (mesh.name == "Canopy") tree = mesh;
                else if (mesh.name == "Balcony") balcony = mesh;
                else if (mesh.name == "Market") market = mesh;
                else Add(mesh, street, mesh == storefronts ? "Shopfronts" : mesh.name, Vector3.zero);
            }
            if (!tree || !balcony || !market || !storefronts || !street.mainTexture) throw new InvalidOperationException("Missing Morning.ncm meshes or sign atlas");
            var quad = Resources.GetBuiltinResource<Mesh>("Quad.fbx");
            for (int i=0; i<4; i++)
            {
                float height = i==2 ? 1.36f : i==1 ? 1.51f : 1.66f;
                var puff = Add(quad, steam, "蒸汽", new Vector3(.93f+i*.75f,height+.39f,4.67f));
                puff.localScale = new Vector3(.82f,1.06f,1);
                puff.localRotation = Quaternion.Euler(15,-30,0);
                puff.GetComponent<MeshRenderer>().shadowCastingMode = ShadowCastingMode.Off;
            }
        }

        Transform Add(Mesh mesh, Material material, string name, Vector3 at)
        {
            var node = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer));
            node.transform.SetParent(root,false);
            node.transform.localPosition = at;
            node.GetComponent<MeshFilter>().sharedMesh = mesh;
            node.GetComponent<MeshRenderer>().sharedMaterial = material;
            return node.transform;
        }

        public void Balcony(float x, float y, float z, float width)
        {
            Add(balcony,street,"阳台",new Vector3(x,y,z)).localScale = new Vector3(width/6.5f,.95f,1);
        }

        public void Market()
        {
            var t = Add(market,street,"好邻居门面",new Vector3(4,0,-15.48f));
            t.localRotation = Quaternion.Euler(0,180,0);
            t.localScale = new Vector3(1.28f,.84f,1);
        }

        public void Tree(float x,float z,int seed)
        {
            var t = Add(tree,street,"香樟",new Vector3(x,0,z));
            t.localRotation = Quaternion.Euler(0,90*(seed%4),0);
            t.localScale = Vector3.one*(.83f+.04f*(seed%5));
        }

        public void Dispose()
        {
            Object.Destroy(street);
            Object.Destroy(steam);
        }
    }
}
