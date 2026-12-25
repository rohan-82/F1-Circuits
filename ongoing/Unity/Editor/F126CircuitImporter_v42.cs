// F1 26 - extra import step for the v4.1 and v4.2 circuits (Editor folder). Works next to F126CircuitImporter.cs, nothing in that file has to change.
//  1. flat and far things no longer cast shadows (road, run-off, terrain, paint, grass cards, distant city): fewer draw calls in every shadow cascade
//  3. the two big Las Vegas hotel sheets keep their full 4096 size
//  2. glow of the pit exit light, the pit signs and the marshal light panels (panels start dark, F126TrackSignals colours them)
// After adding it: right-click the circuit folder > Reimport.
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

public class F126CircuitImporterV41 : AssetPostprocessor
{
    static readonly string[] NoShadow = { "Road", "Verge", "Shoulder", "Terrain", "Markings", "Kerbs", "PitLane", "PitPaint", "PitKerbs", "Runoff", "Grass_c", "FarCity", "SeaFar", "Water", "Streets", "FlagPanel", "PitExitLight", "PitEntryLight", "Crowd_", "Parked", "Floodlights" };
    public override int GetPostprocessOrder() { return 50; }   // after the main importer

    void OnPreprocessTexture()
    {
        string p = assetPath.Replace('\\', '/'); if (!p.Contains("F1_v2_Circuits") && !p.Contains("F1_v4_Circuits")) return;
        string n = System.IO.Path.GetFileNameWithoutExtension(p); if (!n.StartsWith("FacadeVegas")) return;
        var t = (TextureImporter)assetImporter; t.maxTextureSize = n.EndsWith("_MS") ? 1024 : 4096; t.wrapMode = TextureWrapMode.Clamp; t.anisoLevel = 4; t.streamingMipmaps = true;
    }

    void OnPostprocessModel(GameObject g)
    {
        string p = assetPath.Replace('\\', '/'); if (!p.Contains("F1_v2_Circuits") && !p.Contains("F1_v4_Circuits")) return;
        foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true))
        {
            foreach (var n in NoShadow) if (r.name.StartsWith(n)) { r.shadowCastingMode = ShadowCastingMode.Off; break; }
            foreach (var m in r.sharedMaterials)
            {
                if (m == null) continue; int dot = m.name.IndexOf('.'); string b = dot > 0 ? m.name.Substring(0, dot) : m.name;
                if (b == "SignalGreen") Glow(m, new Color(.03f, 1f, .16f) * 5f, true);
                else if (b == "SignalRed") Glow(m, new Color(.10f, .004f, .003f), true);
                else if (b == "SignalAmber") Glow(m, new Color(1f, .62f, .05f) * 5f, true);
                else if (b == "WarmRoom") Glow(m, new Color(.85f, .52f, .26f) * .8f, true);
                else if (b == "PitSigns") Glow(m, Color.white * 1.2f, false);
                else if (b == "TeamBoards") Glow(m, Color.white, false);
                else if (b == "FountainMist" && p.Contains("lasvegas")) Glow(m, new Color(1f, .74f, .36f) * .22f, false);   // fountains are lit gold at night
                else if (b == "FlagPanel") Glow(m, Color.black, false);
            }
        }
    }

    static void Glow(Material m, Color c, bool flat)
    {
        if (flat) m.SetColor("_BaseColor", Color.black);
        else if (m.GetTexture("_BaseMap") != null && m.GetTexture("_EmissionMap") == null)
        {
            string a = AssetDatabase.GetAssetPath(m.GetTexture("_BaseMap")); if (a.EndsWith("_A.png")) { var e = AssetDatabase.LoadAssetAtPath<Texture2D>(a.Replace("_A.png", "_E.png")); if (e != null) m.SetTexture("_EmissionMap", e); }
        }
        m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", c); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None; EditorUtility.SetDirty(m);
    }
}
