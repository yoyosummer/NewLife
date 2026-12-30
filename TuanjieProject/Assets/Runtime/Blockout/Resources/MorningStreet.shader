Shader "NewLife/MorningStreet"
{
    Properties { _MainTex ("Sign atlas", 2D) = "white" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull Off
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
            Varyings vert(float3 pos:POSITION, float3 normal:NORMAL, half4 tint:COLOR, float2 uv:TEXCOORD0)
            {
                Varyings o;
                o.world = TransformObjectToWorld(pos);
                o.positionCS = TransformWorldToHClip(o.world);
                o.normal = TransformObjectToWorldNormal(normal);
                o.uv = uv;
                o.tint = half4(SRGBToLinear(tint.rgb),tint.a);
                return o;
            }
            half4 frag(Varyings i) : SV_Target
            {
                float3 diff = i.world - _StreetFocus.xyz;
                float3 view = GetWorldSpaceNormalizeViewDir(i.world);
                float depth = dot(view,diff);
                float radius = length(diff - depth*view);
                float fade = smoothstep(.34,.93,depth) * (1-smoothstep(.86,1.63,radius/clamp(depth*.19,1,2)));
                float grain = frac(52.982 * frac(dot(floor(i.positionCS.xy),float2(.06711,.005837))));
                clip(grain + .001 - fade * _StreetFocus.w);
                half3 n = normalize(i.normal);
                Light sun = GetMainLight(TransformWorldToShadowCoord(i.world));
                half3 sky = lerp(half3(.22,.16,.13),half3(.55,.64,.75),n.y*.5+.5);
                half3 light = sky + saturate(dot(n,sun.direction))*sun.color*sun.shadowAttenuation*1.14;
                float3 stove = (i.world-float3(2.4,1.85,4.65))*float3(.5,1,1);
                light += half3(.72,.39,.13)*saturate(1-dot(stove,stove)*.43);
                half3 c = i.tint.rgb * (light+i.tint.a*1.55);
                if(i.uv.x>=0) c*=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv).rgb;
                return half4(c/(.94+.28*c),1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
    }
}
