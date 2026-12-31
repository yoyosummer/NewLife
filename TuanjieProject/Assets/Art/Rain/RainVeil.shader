Shader "NewLife/RainVeil"
{
    Properties { _Drops ("Falling drops", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Cull Off ZWrite Off
            Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float _Drops;
            struct Varyings {float4 pos:SV_POSITION; float3 world:TEXCOORD0; float alpha:TEXCOORD1;};
            Varyings vert(float3 p:POSITION, float2 uv:TEXCOORD0)
            {
                Varyings o;
                if(_Drops>.5)
                {
                    float h=frac(uv.x-_Time.y*(.62+.37*uv.y));
                    p.y+=h*8;
                    p.x+=h*.44;
                }
                o.world=TransformObjectToWorld(p);
                o.pos=TransformWorldToHClip(o.world);
                o.alpha=.25+uv.y*.31;
                return o;
            }
            half4 frag(Varyings i):SV_Target
            {
                float3 p=i.world;
                if(_Drops>.5)
                {
                    if (p.y<0 || (p.y<2.46 && p.x>4.13 && p.x<8.04 && p.z>1.36 && p.z<3.02)
                        || (p.y<2.8 && p.z>4.12 && (p.x<.54 || p.x>6.63))) discard;
                    return half4(.62,.76,.92,i.alpha);
                }
                return half4(.17,.35,.39,.28);
            }
            ENDHLSL
        }
    }
}
