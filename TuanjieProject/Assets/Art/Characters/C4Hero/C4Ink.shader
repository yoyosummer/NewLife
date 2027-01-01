Shader "NewLife/C4Ink"
{
    Properties { _MainTex ("Base", 2D) = "white" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        // Thin, tinted silhouette. Offset away from camera to keep facial details readable.
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            Cull Front
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct V {float4 pos:SV_POSITION; half3 color:COLOR;};
            V vert(float3 p:POSITION,float3 n:NORMAL,half4 c:COLOR)
            {
                V o;
                float3 q=TransformObjectToWorld(p)+TransformObjectToWorldNormal(n)*(.006*c.a);
                o.pos=TransformWorldToHClip(q-UNITY_MATRIX_V[2].xyz*.008);
                o.color=SRGBToLinear(c.rgb)*half3(.17,.10,.10)+half3(.018,.009,.014);
                return o;
            }
            half4 frag(V i):SV_Target {return half4(i.color,1);}
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct Outputs {float4 pos:SV_POSITION; half3 normal:TEXCOORD0; half3 pigment:COLOR;};
            Outputs vert(float3 p:POSITION, float3 n:NORMAL, half4 c:COLOR)
            {
                Outputs o;
                o.pos=TransformObjectToHClip(p);
                o.normal=TransformObjectToWorldNormal(n);
                o.pigment=SRGBToLinear(c.rgb);
                return o;
            }
            half4 frag(Outputs i):SV_Target
            {
                half3 n=normalize(i.normal);
                half3 v=normalize(UNITY_MATRIX_V[2].xyz);
                half l=dot(n,normalize(half3(-.42,.8,-.4)));
                half3 shade=lerp(half3(.48,.36,.41),half3(.83,.79,.83),smoothstep(-.14,.03,l));
                shade+=.20*smoothstep(.54,.72,l);
                half edge=smoothstep(.02,.32,abs(dot(n,v)));
                half paper=frac(52.982*frac(dot(floor(i.pos.xy),float2(.06711,.00584))));
                half3 c=shade*i.pigment*(.97+.055*paper);
                c*=lerp(.46,1.,edge);
                return half4(c,1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
    }
}
