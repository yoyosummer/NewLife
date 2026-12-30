using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace NewLife.Blockout
{
    // Combine the paper model by district, with per-face colours and a single sign atlas.
    internal sealed class ModelParts
    {
        readonly List<Vector3> vertices = new List<Vector3>();
        readonly List<Color32> colors = new List<Color32>();
        readonly List<int> triangles = new List<int>();
        readonly List<Vector2> uvs = new List<Vector2>();
        readonly Dictionary<int, Color32> palette = new Dictionary<int, Color32>();
        readonly bool cutaway;
        public ModelParts(bool cutaway = true) => this.cutaway = cutaway;

        Color32 Paint(int rgb)
        {
            if (!palette.TryGetValue(rgb, out var paint))
            {
                Color color = new Color32((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb,
                    (byte)(cutaway ? 255 : 0));
                paint = color.linear;
                palette.Add(rgb, paint);
            }
            return paint;
        }

        void Face(Vector3 a, Vector3 b, Vector3 c, Vector3 d, int color, int text = -1)
        {
            int k = vertices.Count;
            vertices.Add(a); vertices.Add(b); vertices.Add(c); vertices.Add(d);
            for (int i = 0; i < 4; ++i) colors.Add(Paint(color));
            triangles.Add(k); triangles.Add(k+1); triangles.Add(k+2);
            triangles.Add(k); triangles.Add(k+2); triangles.Add(k+3);
            if (text < 0)
            {
                for (int i = 0; i < 4; ++i) uvs.Add(Vector2.left);
                return;
            }
            float y = text / 16f;
            uvs.Add(new Vector2(.002f, y + .001f)); uvs.Add(new Vector2(.002f, y + .0615f));
            uvs.Add(new Vector2(.998f, y + .0615f)); uvs.Add(new Vector2(.998f, y + .001f));
        }

        public void Box(float x, float y, float z, float w, float h, float depth, int color,
            float tilt = 0, int sign = -1)
        {
            var center = new Vector3(x,y,z);
            var q = Quaternion.Euler(tilt,0,0);
            var u = Vector3.right * (.5f*w);
            var v = q * Vector3.up * (.5f*h);
            var t = q * Vector3.forward * (.5f*depth);
            var a = center-u-v-t; var b = center-u+v-t; var c = center+u+v-t; var d = center+u-v-t;
            var e = center-u-v+t; var f = center-u+v+t; var g = center+u+v+t; var j = center+u-v+t;
            Face(a,b,c,d,color,sign); Face(j,g,f,e,color);
            Face(e,f,b,a,color); Face(d,c,g,j,color);
            Face(b,f,g,c,color); Face(e,a,d,j,color);
        }

        public void Round(float x,float y,float z,float w,float h,float d,int color,bool ball=false,int sides=10)
        {
            int bands = ball ? 6 : 3;
            Vector3 Point(int i, int band)
            {
                float angle = i * (2*Mathf.PI/sides);
                float latitude = Mathf.PI * (band/(float)bands - .5f);
                float r = band == 0 || band == bands ? 0 : ball ? Mathf.Cos(latitude) : 1;
                float elevation = ball ? Mathf.Sin(latitude) : band < 2 ? -1 : 1;
                return new Vector3(x+w*.5f*r*Mathf.Cos(angle), y+h*.5f*elevation,
                    z+d*.5f*r*Mathf.Sin(angle));
            }
            for (int k=0;k<bands;k++)
                for (int i=0;i<sides;i++)
                    Face(Point(i,k),Point(i,k+1),Point(i+1,k+1),Point(i+1,k),color);
        }

        public void Ring(float x,float y,float z,float radius,float width,int color)
        {
            Vector3 P(int i,float r) => new Vector3(x+r*Mathf.Cos(i*Mathf.PI/24), y, z+r*Mathf.Sin(i*Mathf.PI/24));
            for (int i=0;i<48;++i)
                Face(P(i,radius),P(i+1,radius),P(i+1,radius+width),P(i,radius+width),color);
        }

        public Transform Finish(string name, Transform parent, Material material)
        {
            var mesh = new Mesh {name=name, indexFormat=IndexFormat.UInt32};
            mesh.SetVertices(vertices);
            mesh.SetColors(colors);
            mesh.SetUVs(0,uvs);
            mesh.SetTriangles(triangles,0);
            mesh.RecalculateNormals();
            mesh.UploadMeshData(true);
            var part = new GameObject(name,typeof(MeshFilter),typeof(MeshRenderer));
            part.GetComponent<MeshFilter>().sharedMesh = mesh;
            part.AddComponent<GeneratedStreetMesh>();
            part.GetComponent<MeshRenderer>().sharedMaterial = material;
            part.transform.SetParent(parent,false);
            return part.transform;
        }
    }
}
