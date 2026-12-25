// F1 26 - marshal light panels and the pit exit light of the v4 circuits.
// Put it on the circuit's root object (or any parent). Everything is found by name, nothing to wire up.
//   panels : FlagPanel_01 ... FlagPanel_21 (FIA numbers; Lusail has FlagPanel_08 and FlagPanel_08b)
//   exit   : PitExitLight_Red, PitExitLight_Green
//   entry  : PitEntryLight_Red, PitEntryLight_Green (v4.2)
//   warning: PitExitWarning_1, _2 ... yellow arrows before the pit exit (only where the FIA drawing has them, v4.2)
// Positions, lap distance and side of every panel: <circuit>_track_data.json, "_new_flagPanels".
using System.Collections.Generic;
using UnityEngine;

public class F126TrackSignals : MonoBehaviour
{
    public enum Flag { Off, Green, Yellow, DoubleYellow, Red, SafetyCar, Blue, White }
    [Tooltip("Brightness of a lit panel (HDR, bloom picks it up)")] public float brightness = 6f;
    [Tooltip("Flashes per second for yellow, double yellow and safety car")] public float flashRate = 2.5f;

    class Panel { public int id; public Renderer r; public Flag flag; }
    readonly List<Panel> panels = new List<Panel>(); readonly List<Renderer> warn = new List<Renderer>(); Renderer exitRed, exitGreen, entryRed, entryGreen; MaterialPropertyBlock mpb; bool exitOpen = true, entryOpen = true, lastBeat;
    static readonly int Emission = Shader.PropertyToID("_EmissionColor");

    void Awake()
    {
        mpb = new MaterialPropertyBlock();
        foreach (var r in GetComponentsInChildren<Renderer>(true))
        {
            string n = r.name;
            if (n.StartsWith("PitExitWarning_")) { warn.Add(r); continue; }
            if (n.StartsWith("FlagPanel_") && n.Length >= 12 && int.TryParse(n.Substring(10, 2), out int id)) panels.Add(new Panel { id = id, r = r });
            else if (n == "PitExitLight_Red") exitRed = r;
            else if (n == "PitExitLight_Green") exitGreen = r;
            else if (n == "PitEntryLight_Red") entryRed = r;
            else if (n == "PitEntryLight_Green") entryGreen = r;
        }
        SetAll(Flag.Off); SetPitExit(true); SetPitEntry(true); SetPitExitWarning(false);
    }

    /// One panel by its FIA number.
    public void Set(int id, Flag f) { foreach (var p in panels) if (p.id == id) { p.flag = f; Paint(p, true); } }
    public void SetAll(Flag f) { foreach (var p in panels) { p.flag = f; Paint(p, true); } }
    /// Green = pit exit open, red = closed.
    public void SetPitExit(bool open)
    {
        exitOpen = open; Glow(exitGreen, open ? new Color(.03f, 1f, .16f) * brightness : new Color(.004f, .05f, .01f)); Glow(exitRed, open ? new Color(.08f, .003f, .002f) : new Color(1f, .02f, .01f) * brightness);
    }
    /// Green = pit entry open, red = closed (red flag, pit lane closed).
    public void SetPitEntry(bool open)
    {
        entryOpen = open; Glow(entryGreen, open ? new Color(.03f, 1f, .16f) * brightness : new Color(.004f, .05f, .01f)); Glow(entryRed, open ? new Color(.08f, .003f, .002f) : new Color(1f, .02f, .01f) * brightness);
    }
    /// Yellow arrows for drivers on the track: true while a car is leaving the pits.
    public void SetPitExitWarning(bool on) { foreach (var r in warn) Glow(r, on ? new Color(1f, .62f, .05f) * brightness : new Color(.05f, .03f, .003f)); }
    public bool PitEntryOpen { get { return entryOpen; } }
    public bool PitExitOpen { get { return exitOpen; } }
    public int Count { get { return panels.Count; } }

    void Update()
    {
        bool beat = Mathf.Repeat(Time.time * flashRate, 1f) < .5f; if (beat == lastBeat) return; lastBeat = beat;
        foreach (var p in panels) if (p.flag == Flag.Yellow || p.flag == Flag.DoubleYellow || p.flag == Flag.SafetyCar) Paint(p, beat);
    }

    void Paint(Panel p, bool on)
    {
        Color c;
        switch (p.flag)
        {
            case Flag.Green: c = new Color(.03f, 1f, .12f); break;
            case Flag.Yellow: case Flag.SafetyCar: c = new Color(1f, .62f, 0f); break;
            case Flag.DoubleYellow: c = new Color(1f, .62f, 0f); if (!on) { Glow(p.r, c * brightness * .25f); return; } break;
            case Flag.Red: c = new Color(1f, .02f, .01f); break;
            case Flag.Blue: c = new Color(.02f, .15f, 1f); break;
            case Flag.White: c = Color.white; break;
            default: Glow(p.r, Color.black); return;
        }
        Glow(p.r, on ? c * brightness : Color.black);
    }

    void Glow(Renderer r, Color c)
    {
        if (r == null) return;
        r.GetPropertyBlock(mpb); mpb.SetColor(Emission, c); r.SetPropertyBlock(mpb);
    }
}
