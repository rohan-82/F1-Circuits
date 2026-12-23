// F1 26 v2.0 circuit packs - import helper (Editor only). Drop the pack folder anywhere under Assets.
// Works only on models/textures that live in a folder whose path contains "F1_v2_Circuits".
using System.IO;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

public class F126CircuitImporter : AssetPostprocessor
{
    const string Tag = "F1_v2_Circuits";
    static readonly HashSet<string> Cutout = new HashSet<string> { "CatchFence", "Leaves", "LeavesDry", "Cypress", "PalmFrond", "CrowdRow", "GrassCard", "IronRail" };
    static readonly HashSet<string> Decal = new HashSet<string> { "WearLine", "WearPatch", "WearCrack" };   // road wear skin: alpha blended, no shadows
    static readonly HashSet<string> Glass = new HashSet<string> { "BlueGlassRail", "CabinGlass", "FountainMist" };
    static readonly Dictionary<string, Color> Glow = new Dictionary<string, Color>
    {
        { "LightPanel", new Color(1f, .95f, .86f) * 6f }, { "LightRed", new Color(1f, .03f, .02f) * 6f }, { "LightGreen", new Color(.05f, 1f, .2f) * 2.5f },
        { "NeonPink", new Color(1f, .08f, .45f) * 5f }, { "NeonCyan", new Color(.05f, .75f, 1f) * 5f }, { "NeonAmber", new Color(1f, .55f, .13f) * 5f }
    };
    static readonly Dictionary<string, Color> Flat = new Dictionary<string, Color>
    {
        { "BlueGlassRail", new Color(.35f, .5f, .58f, .35f) }, { "CabinGlass", new Color(.25f, .35f, .45f, .5f) }, { "FountainMist", new Color(.85f, .92f, 1f, .22f) },
        { "MarinaWater", new Color(.05f, .36f, .55f) }, { "Bark", new Color(.17f, .115f, .075f) }, { "FlagGreen", new Color(.02f, .25f, .05f) }, { "FlagRed", new Color(.55f, .015f, .025f) }, { "FlagYellow", new Color(.85f, .52f, .02f) },
        { "CarWhite", new Color(.72f, .72f, .70f) }, { "CarSilver", new Color(.36f, .37f, .38f) }, { "CarBlack", new Color(.02f, .02f, .022f) },
        { "CarRed", new Color(.38f, .02f, .02f) }, { "CarBlue", new Color(.03f, .07f, .22f) }, { "CarGlass", new Color(.015f, .02f, .025f) },
        { "Tyre", new Color(.02f, .02f, .02f) }, { "OldStone", new Color(.43f, .35f, .24f) }, { "OldStoneDark", new Color(.27f, .21f, .14f) },
        { "PoolWater", new Color(.03f, .42f, .62f) }, { "PoolTile", new Color(.45f, .75f, .82f) }, { "YachtWhite", new Color(.86f, .87f, .88f) }, { "YachtNavy", new Color(.012f, .025f, .07f) },
        { "YachtGrey", new Color(.32f, .34f, .36f) }, { "YachtGlass", new Color(.012f, .016f, .02f) }, { "SunPad", new Color(.75f, .70f, .60f) }, { "GoldLeaf", new Color(.62f, .40f, .10f) },
        { "WindowDark", new Color(.03f, .04f, .05f) }, { "BalconySlab", new Color(.74f, .72f, .67f) }, { "AwningRed", new Color(.42f, .02f, .03f) }, { "ChapelCream", new Color(.72f, .60f, .40f) },
        { "TunnelStripe", new Color(.55f, .04f, .05f) }, { "Marble", new Color(.80f, .78f, .73f) }, { "BalloonBlue", new Color(.02f, .06f, .32f) }
    };
    bool Ours { get { return assetPath.Replace('\\', '/').Contains(Tag); } }

    void OnPreprocessTexture()
    {
        if (!Ours) return;
        var t = (TextureImporter)assetImporter; string n = Path.GetFileNameWithoutExtension(assetPath);
        if (n.EndsWith("_N")) t.textureType = TextureImporterType.NormalMap;
        else if (n.EndsWith("_MS")) t.sRGBTexture = false;
        t.anisoLevel = n.StartsWith("Asphalt") || n.StartsWith("Kerb") || n.StartsWith("Terrain") || n.StartsWith("Verge") || n.StartsWith("GroundDetail") ? 8 : 2;
        t.maxTextureSize = n.StartsWith("TerrainMacro") || n.StartsWith("SphereLED") || n.StartsWith("Verge") ? 4096 : 2048;
        t.mipmapEnabled = true;
    }

    void OnPreprocessModel()
    {
        if (!Ours) return;
        var m = (ModelImporter)assetImporter;
        m.globalScale = 1f; m.importAnimation = false; m.animationType = ModelImporterAnimationType.None; m.importCameras = false; m.importLights = false;
        m.isReadable = assetPath.Contains("00_Collision") || assetPath.Contains("01_Surface");   // colliders, skid marks
        m.meshCompression = ModelImporterMeshCompression.Off;                                      // compression would move the road surface
        m.weldVertices = true; m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
    }

    Material OnAssignMaterialModel(Material src, Renderer r)
    {
        if (!Ours) return null;
        string root = Path.GetDirectoryName(Path.GetDirectoryName(assetPath)).Replace('\\', '/');   // .../<circuit>
        string dir = root + "/Materials"; string path = dir + "/" + src.name + ".mat";
        var old = AssetDatabase.LoadAssetAtPath<Material>(path); if (old != null) return old;
        if (!Directory.Exists(dir)) Directory.CreateDirectory(dir);
        var shader = Shader.Find("Universal Render Pipeline/Lit"); if (shader == null) return null;
        var m = new Material(shader); m.enableInstancing = true;
        Texture2D a = Tex(root, src.name + "_A"), n = Tex(root, src.name + "_N"), ms = Tex(root, src.name + "_MS"), e = Tex(root, src.name + "_E");
        Color c;
        if (a != null) m.SetTexture("_BaseMap", a);
        if (Flat.TryGetValue(src.name, out c)) m.SetColor("_BaseColor", c);
        if (n != null) { m.SetTexture("_BumpMap", n); m.EnableKeyword("_NORMALMAP"); }
        if (ms != null) { m.SetTexture("_MetallicGlossMap", ms); m.EnableKeyword("_METALLICSPECGLOSSMAP"); m.SetFloat("_Smoothness", 1f); }
        else m.SetFloat("_Smoothness", Glass.Contains(src.name) || src.name == "MarinaWater" || src.name == "CarGlass" || src.name == "PoolWater" || src.name == "YachtGlass" || src.name == "WindowDark" ? .92f : src.name.StartsWith("Yacht") ? .85f : src.name.StartsWith("Car") ? .75f : .12f);
        if (Glow.TryGetValue(src.name, out c)) { m.SetColor("_BaseColor", Color.black); Emit(m, c, null); }
        else if (e != null && (assetPath.Contains("lasvegas") || src.name == "LEDScreens" || src.name == "SphereLED")) Emit(m, Color.white * (src.name == "SphereLED" || src.name == "LEDScreens" ? 2f : 1f), e);
        if (src.name == "TerrainMacro" || src.name.StartsWith("Verge"))   // close-up grain over the large ground textures
        {
            Texture2D da = Tex(root, "GroundDetail_A"), dn = Tex(root, "GroundDetail_N"); var tile = src.name == "TerrainMacro" ? new Vector2(700f, 700f) : new Vector2(150f, 46f);
            if (da != null) { m.SetTexture("_DetailAlbedoMap", da); m.SetTextureScale("_DetailAlbedoMap", tile); }
            if (dn != null) { m.SetTexture("_DetailNormalMap", dn); m.SetTextureScale("_DetailNormalMap", tile); m.SetFloat("_DetailNormalMapScale", .6f); }
            if (da != null || dn != null) m.EnableKeyword("_DETAIL_MULX2");
        }
        if (Cutout.Contains(src.name)) { m.SetFloat("_AlphaClip", 1f); m.SetFloat("_Cutoff", .4f); m.SetFloat("_Cull", 0f); m.EnableKeyword("_ALPHATEST_ON"); m.renderQueue = 2450; }
        if (Glass.Contains(src.name) || Decal.Contains(src.name))
        {
            m.SetFloat("_Surface", 1f); m.SetFloat("_SrcBlend", 5f); m.SetFloat("_DstBlend", 10f); m.SetFloat("_ZWrite", 0f); m.SetFloat("_Cull", 0f);
            m.SetOverrideTag("RenderType", "Transparent"); m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); m.renderQueue = Decal.Contains(src.name) ? 2510 : 3000;
        }
        AssetDatabase.CreateAsset(m, path); return m;
    }

    static void Emit(Material m, Color c, Texture2D t)
    {
        m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", c); if (t != null) m.SetTexture("_EmissionMap", t);
        m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
    }

    static Texture2D Tex(string root, string n)
    {
        foreach (var x in new[] { ".png", ".jpg" }) { var t = AssetDatabase.LoadAssetAtPath<Texture2D>(root + "/Textures/" + n + x); if (t != null) return t; }
        return null;
    }

    void OnPostprocessModel(GameObject g)
    {
        if (!Ours) return;
        var lod = new Dictionary<string, Renderer[]>(); var owner = new Dictionary<string, GameObject>();
        foreach (var f in g.GetComponentsInChildren<MeshFilter>(true))
        {
            string n = f.name; var r = f.GetComponent<MeshRenderer>();
            if (n.EndsWith("_Collider")) { var mc = f.gameObject.AddComponent<MeshCollider>(); mc.sharedMesh = f.sharedMesh; if (r != null) Object.DestroyImmediate(r); continue; }
            if (n == "RoadWear" && r != null) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = true; }
            int k = n.LastIndexOf("_LOD"); if (k < 0 || r == null) continue;
            string b = n.Substring(0, k); if (!lod.ContainsKey(b)) { lod[b] = new Renderer[2]; owner[b] = f.transform.parent != null ? f.transform.parent.gameObject : g; }
            int i = n[n.Length - 1] - '0'; if (i >= 0 && i < 2) lod[b][i] = r;
        }
        foreach (var kv in lod)
        {
            if (kv.Value[0] == null || kv.Value[1] == null || owner[kv.Key].GetComponent<LODGroup>() != null) continue;
            var lg = owner[kv.Key].AddComponent<LODGroup>(); bool big = kv.Key.StartsWith("Sphere");
            lg.SetLODs(new[] { new LOD(big ? .25f : .55f, new[] { kv.Value[0] }), new LOD(big ? .001f : .02f, new[] { kv.Value[1] }) }); lg.RecalculateBounds();
        }
    }
}
