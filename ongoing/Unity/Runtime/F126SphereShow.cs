// F1 26 - slideshow on the Las Vegas Sphere.
// Put it on the circuit's root object (or on the Sphere). Nothing to wire up:
//   pictures : every picture in a folder  Resources/Sphere_Slides , played in name order (01_..., 02_...), looping
//   one picture longer or shorter: put the seconds at the end of its name, for example 03_black_hole_15s
//   your own pictures: twice as wide as high (2048 x 1024). The lowest third is hidden, the ball is cut off there.
//   video instead of pictures: drop a clip into "Video"
// Change the numbers in the Inspector while the game is stopped, Unity forgets changes made during Play.
using System;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.Video;

public class F126SphereShow : MonoBehaviour
{
    [Tooltip("How long each picture stays, unless its name ends with its own time (_15s)")] public float secondsPerPicture = 8f;
    [Tooltip("Length of the fade from one picture to the next")] public float fadeSeconds = 1f;
    [Tooltip("Degrees per second the picture turns round the ball, 0 = still")] public float turnSpeed = 3f;
    [Tooltip("Above 1 the ball glows when bloom is on")] public float brightness = 1.6f;
    [Tooltip("Folder with the pictures, inside any folder called Resources")] public string folder = "Sphere_Slides";
    [Tooltip("Optional: plays this clip instead of the pictures (1024 x 512, no sound is enough)")] public VideoClip video;

    static readonly int A = Shader.PropertyToID("_SlideA"), B = Shader.PropertyToID("_SlideB"), Blend = Shader.PropertyToID("_Blend"), Turn = Shader.PropertyToID("_Turn"), Bright = Shader.PropertyToID("_Brightness");
    readonly List<Texture2D> slides = new List<Texture2D>(); readonly List<float> times = new List<float>();
    Material mat; RenderTexture screen; int now; float clock, turn;

    void Start()
    {
        var shader = Shader.Find("F126/SphereSlides");
        if (shader == null) { Debug.LogWarning("Sphere show: shader F126/SphereSlides not found, the still picture stays."); enabled = false; return; }
        var balls = new List<Renderer>(); Collect(GetComponentsInChildren<Renderer>(true), balls);
        if (balls.Count == 0) Collect(FindObjectsByType<Renderer>(FindObjectsInactive.Include, FindObjectsSortMode.None), balls);
        if (balls.Count == 0) { Debug.LogWarning("Sphere show: no Sphere found."); enabled = false; return; }
        mat = new Material(shader) { name = "SphereShow" };
        if (video != null) PlayVideo(); else if (!LoadPictures()) { enabled = false; return; }
        foreach (var r in balls) r.sharedMaterial = mat;
        mat.SetFloat(Bright, brightness);
    }

    static void Collect(Renderer[] all, List<Renderer> into)
    {
        foreach (var r in all) if (r.name.StartsWith("Sphere_LOD", StringComparison.Ordinal)) into.Add(r);
    }

    bool LoadPictures()
    {
        slides.AddRange(Resources.LoadAll<Texture2D>(folder)); slides.Sort((p, q) => string.CompareOrdinal(p.name, q.name));
        if (slides.Count == 0) { Debug.LogWarning("Sphere show: no pictures in Resources/" + folder); return false; }
        foreach (var t in slides)
        {
            t.wrapModeU = TextureWrapMode.Repeat; t.wrapModeV = TextureWrapMode.Clamp;
            var m = Regex.Match(t.name, @"_(\d+)s$"); times.Add(m.Success ? float.Parse(m.Groups[1].Value) : secondsPerPicture);
        }
        Show(0); return true;
    }

    void PlayVideo()
    {
        screen = new RenderTexture(1024, 512, 0) { name = "SphereVideo", wrapModeU = TextureWrapMode.Repeat, wrapModeV = TextureWrapMode.Clamp };
        var p = gameObject.AddComponent<VideoPlayer>(); p.clip = video; p.isLooping = true; p.audioOutputMode = VideoAudioOutputMode.None; p.renderMode = VideoRenderMode.RenderTexture; p.targetTexture = screen; p.Play();
        mat.SetTexture(A, screen); mat.SetTexture(B, screen);
    }

    void Show(int i) { now = i; clock = 0f; mat.SetTexture(A, slides[i]); mat.SetTexture(B, slides[(i + 1) % slides.Count]); mat.SetFloat(Blend, 0f); }

    /// Jump to one picture, for example the game name when somebody wins.
    public void Jump(int i) { if (slides.Count > 0) Show(((i % slides.Count) + slides.Count) % slides.Count); }

    void Update()
    {
        turn = Mathf.Repeat(turn + turnSpeed / 360f * Time.deltaTime, 1f); mat.SetFloat(Turn, turn);
        if (slides.Count < 2) return;
        clock += Time.deltaTime; float stay = Mathf.Max(.1f, times[now]), fade = Mathf.Max(.01f, fadeSeconds);
        if (clock >= stay + fade) { Show((now + 1) % slides.Count); return; }
        mat.SetFloat(Blend, Mathf.SmoothStep(0f, 1f, (clock - stay) / fade));
    }

    void OnDestroy() { if (mat != null) Destroy(mat); if (screen != null) screen.Release(); }
}
