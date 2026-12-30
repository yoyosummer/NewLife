Shader "NewLife/MorningSteam"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            ZWrite Off
            Cull Off
            Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct V { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float seed:TEXCOORD1; };
            V vert(float3 p:POSITION,float2 uv:TEXCOORD0)
            {
                V o; o.pos=TransformObjectToHClip(p);o.uv=uv;o.seed=GetObjectToWorldMatrix()._m03*17;return o;
            }
            half4 frag(V i):SV_Target
            {
                float sum=0;
                for(int j=0;j<5;j++){
                    float h=frac(_Time.y*.68+i.seed+j*.21);
                    float2 center=float2(.49+.11*h+.11*sin(i.seed+j*2.3+5*h),.1+.77*h);
                    float2 d=(i.uv-center)/float2(.13+.20*h,.14+.09*h);
                    sum+=saturate(1-dot(d,d))*sin(3.14159*h);
                }
                return half4(1,.94,.84,.26*sum);
            }
            ENDHLSL
        }
    }
}
