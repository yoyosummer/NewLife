using System.IO;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

// Tools/Morning/export.py writes little-endian arrays, decoded only on asset import.
[ScriptedImporter(1, "ncm")]
public sealed class MorningImporter : ScriptedImporter
{
    public override void OnImportAsset(AssetImportContext context)
    {
        using var source = File.OpenRead(context.assetPath);
        using var zip = new System.IO.Compression.GZipStream(source, System.IO.Compression.CompressionMode.Decompress);
        using var input = new BinaryReader(zip);
        if (input.ReadUInt32() != 0x314d434e) throw new InvalidDataException("Expected NCM1");
        var atlas = new Texture2D(2, 2, TextureFormat.RGB24, true) { name = "MorningSigns", filterMode = FilterMode.Trilinear };
        if (!atlas.LoadImage(input.ReadBytes(input.ReadInt32()), true)) throw new InvalidDataException("Invalid sign atlas");
        context.AddObjectToAsset(atlas.name, atlas);
        int count = input.ReadInt32();
        for (int part = 0; part < count; part++)
        {
            var mesh = new Mesh { name = input.ReadString(), indexFormat = IndexFormat.UInt32 };
            int vertices = input.ReadInt32(), indices = input.ReadInt32();
            if (vertices <= 0 || vertices > 1000000 || indices <= 0 || indices > 6000000 || indices % 3 != 0)
                throw new InvalidDataException("Invalid street geometry");
            var positions = new Vector3[vertices];
            var normals = new Vector3[vertices];
            var colors = new Color32[vertices];
            var uv = new Vector2[vertices];
            var triangles = new int[indices];
            for (int i=0;i<vertices;i++) positions[i] = ReadPoint(input);
            for (int i=0;i<vertices;i++) normals[i] = ReadPoint(input);
            for (int i=0;i<vertices;i++) colors[i] = new Color32(input.ReadByte(),input.ReadByte(),input.ReadByte(),input.ReadByte());
            for (int i=0;i<vertices;i++) uv[i] = new Vector2(input.ReadSingle(),input.ReadSingle());
            for (int i=0;i<indices;i++) triangles[i] = input.ReadInt32();
            mesh.vertices = positions;
            mesh.normals = normals;
            mesh.colors32 = colors;
            mesh.uv = uv;
            mesh.triangles = triangles;
            mesh.UploadMeshData(true);
            context.AddObjectToAsset(mesh.name, mesh);
            if (mesh.name == "Shopfronts") context.SetMainObject(mesh);
        }
    }

    static Vector3 ReadPoint(BinaryReader reader) =>
        new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
}
