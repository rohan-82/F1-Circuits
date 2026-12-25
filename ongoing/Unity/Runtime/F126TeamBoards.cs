// F1 26 - team names and colours along the pit lane (v4.2 circuits).
// Put it on the circuit's root object. Everything is found by name, nothing to wire up.
//   TeamSlot_01_t01 ... TeamSlot_11_t10 : slot 1 is the first team box after the pit entry, "t" is the team baked into the model
//   One object per slot holds the name boards (pit wall and garages) and every part in the team's colour (stand, crew, overhead arms).
//   TeamBoards_A.png has one row per team, in the same order as Teams.All in the game:
//   0 Red Bull, 1 McLaren, 2 Ferrari, 3 Mercedes, 4 Aston Martin, 5 Williams, 6 Racing Bulls, 7 Audi, 8 Alpine, 9 Haas, 10 Cadillac, 11-15 free (grey, no name)
// Real 2026 order (last season's constructors standings): 1,3,0,2,5,6,4,9,7,8,10. That is what the models show without this script.
// Career mode: at the end of a season save Career.Constructors(), next season call SetOrder(thatList) and give the cars their boxes in the same order.
using System.Collections.Generic;
using UnityEngine;

public class F126TeamBoards : MonoBehaviour
{
    const int Rows = 16;
    class Slot { public int number, baked; public readonly List<Renderer> parts = new List<Renderer>(); }
    readonly SortedDictionary<int, Slot> slots = new SortedDictionary<int, Slot>(); readonly Dictionary<int, Material> made = new Dictionary<int, Material>();

    void Awake() { Find(); }

    void Find()
    {
        if (slots.Count > 0) return;
        foreach (var r in GetComponentsInChildren<Renderer>(true))
        {
            string n = r.name; if (!n.StartsWith("TeamSlot_") || n.Length < 15) continue;
            int slot, team; if (!int.TryParse(n.Substring(9, 2), out slot) || !int.TryParse(n.Substring(13, 2), out team)) continue;
            Slot s; if (!slots.TryGetValue(slot, out s)) { s = new Slot { number = slot, baked = team }; slots[slot] = s; }
            s.parts.Add(r);
        }
    }

    /// teams[0] = team index of the first box after the pit entry, teams[1] = the next one, and so on.
    public void SetOrder(IList<int> teams)
    {
        Find(); foreach (var s in slots.Values) if (s.number - 1 < teams.Count) Show(s, teams[s.number - 1]);
    }

    void Show(Slot s, int team)
    {
        int shift = s.baked - Mathf.Clamp(team, 0, Rows - 1);
        foreach (var r in s.parts)
        {
            if (r.sharedMaterial == null) continue;
            Material m; if (!made.TryGetValue(shift, out m)) { m = new Material(r.sharedMaterial) { name = "TeamBoards_shift" + shift }; m.mainTextureOffset = new Vector2(0f, shift / (float)Rows); made[shift] = m; }
            r.sharedMaterial = m;
        }
    }

    void OnDestroy() { foreach (var m in made.Values) Destroy(m); }
}
