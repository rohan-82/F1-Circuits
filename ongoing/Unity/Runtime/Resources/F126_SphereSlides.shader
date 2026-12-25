// F1 26 - picture show on the Las Vegas Sphere (URP). Blends two pictures and turns them slowly round the ball.
// Keep this file inside a folder called "Resources", then it is always part of the build.
Shader "F126/SphereSlides"
{
    Properties
    {
        [NoScaleOffset] _SlideA ("Picture now", 2D) = "black" {}
        [NoScaleOffset] _SlideB ("Picture next", 2D) = "black" {}
        _Blend ("Fade", Range(0,1)) = 0
        _Turn ("Turn", Float) = 0
        _Brightness ("Brightness", Float) = 1.6
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_SlideA); SAMPLER(sampler_SlideA);
            TEXTURE2D(_SlideB); SAMPLER(sampler_SlideB);
            CBUFFER_START(UnityPerMaterial)
                float _Blend; float _Turn; float _Brightness;
            CBUFFER_END
            struct Attributes { float4 positionOS : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float fog : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings vert (Attributes v)
            {
                Varyings o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz); o.uv = float2(v.uv.x + _Turn, v.uv.y); o.fog = ComputeFogFactor(o.positionCS.z); return o;
            }
            half4 frag (Varyings i) : SV_Target
            {
                half3 a = SAMPLE_TEXTURE2D(_SlideA, sampler_SlideA, i.uv).rgb, b = SAMPLE_TEXTURE2D(_SlideB, sampler_SlideB, i.uv).rgb;
                half3 c = lerp(a, b, _Blend) * _Brightness;
                return half4(MixFog(c, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            ZWrite On
            ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _Blend; float _Turn; float _Brightness;
            CBUFFER_END
            float4 vert (float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half frag () : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
