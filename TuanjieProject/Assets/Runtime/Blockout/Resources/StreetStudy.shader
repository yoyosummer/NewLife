Shader "NewLife/StreetStudy"
{
    Properties { _MainTex ("Shop lettering", 2D) = "black" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_MainTex);
            SAMPLER(sampler_MainTex);
            float4 _StreetFocus;
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 world : TEXCOORD0;
                half3 normal : TEXCOORD1;
                float2 uv : TEXCOORD2;
                half4 tint : COLOR;
            };
            Varyings vert(float3 pos : POSITION, float3 normal : NORMAL, half4 tint : COLOR, float2 uv : TEXCOORD0)
            {
                Varyings o;
                o.world = TransformObjectToWorld(pos);
                o.positionCS = TransformWorldToHClip(o.world);
                o.normal = TransformObjectToWorldNormal(normal);
                o.uv = uv;
                o.tint = tint;
                return o;
            }
            half4 frag(Varyings i) : SV_Target
            {
                // Keep nearby walls intact and cut only the portion between camera and pedestrian.
                if (i.tint.a > .5 && _StreetFocus.w > 0)
                {
                    float3 diff = i.world - _StreetFocus.xyz;
                    float3 view = GetWorldSpaceNormalizeViewDir(i.world);
                    float depth = dot(view, diff);
                    float radius = length(diff - depth * view);
                    float fade = smoothstep(.24, .58, depth) * (1 - smoothstep(1.03, 2.3, radius / clamp(depth * .23, 1, 2.2)));
                    float grain = frac(52.982 * frac(dot(floor(i.positionCS.xy), float2(.06711,.005837))));
                    clip(grain + .001 - fade);
                }
                half3 n = normalize(i.normal);
                Light sun = GetMainLight(TransformWorldToShadowCoord(i.world));
                half3 sky = lerp(half3(.19,.17,.15), half3(.48,.57,.68), n.y * .5 + .5);
                half3 light = sky + saturate(dot(n, sun.direction)) * sun.color * sun.shadowAttenuation;
                half3 c = i.tint.rgb * light;
                // Variation in the pavement, with contact darkening near the shop line.
                if(i.world.y < .05 && n.y > .95 && i.tint.a < .5)
                {
                    float2 tile = floor(i.world.xz * float2(.5,1));
                    float noise = frac(52.982 * frac(dot(tile,float2(.06711,.005837))));
                    float2 p = abs(i.world.xz - float2(3,7.85)) - float2(10,3.45);
                    float edge = saturate(max(p.x,p.y)*.5);
                    c *= (.83 + .115*noise) * lerp(.65,1.,edge);
                }
                if (i.uv.x >= 0)
                    c = lerp(c, half3(1,.955,.81), SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv).a);
                return half4(c,1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
    }
}
