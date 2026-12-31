Shader "NewLife/RainStreet"
{
    Properties { _MainTex ("Signs", 2D) = "white" {} }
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
            float4 _RainFocus;
            float _RainSale;
            struct Varyings
            {
                float4 pos : SV_POSITION;
                float3 world : TEXCOORD0;
                half3 normal : TEXCOORD1;
                float2 uv : TEXCOORD2;
                half4 tint : COLOR;
            };
            Varyings vert(float3 p:POSITION, float3 n:NORMAL, half4 tint:COLOR, float2 uv:TEXCOORD0)
            {
                Varyings o;
                o.world=TransformObjectToWorld(p);
                o.pos=TransformWorldToHClip(o.world);
                o.normal=TransformObjectToWorldNormal(n);
                o.uv=uv;
                o.tint=half4(SRGBToLinear(tint.rgb),tint.a);
                return o;
            }
            float hash(float2 p)
            {
                float3 a=frac(p.xyx*.1031);
                a+=dot(a,a.yzx+33.33);
                return frac((a.x+a.y)*a.z);
            }
            float noise(float2 p)
            {
                float2 q=floor(p), f=frac(p);
                f=f*f*(3-2*f);
                return lerp(lerp(hash(q),hash(q+float2(1,0)),f.x),
                            lerp(hash(q+float2(0,1)),hash(q+1),f.x),f.y);
            }
            float warm(float3 p,float3 center)
            {
                float3 v=(p-center)*float3(.71,1,1);
                return saturate(1-dot(v,v)*.46);
            }
            half4 frag(Varyings i):SV_Target
            {
                float3 p=i.world, view=GetWorldSpaceNormalizeViewDir(p);
                float3 delta=p-_RainFocus.xyz;
                float depth=dot(view,delta);
                float fade=smoothstep(.38,.85,depth)*(1-smoothstep(.46,1.07,length(delta-view*depth)));
                float grain=hash(floor(i.pos.xy));
                clip(.001+grain-fade*_RainFocus.w);
                half3 n=normalize(i.normal);
                Light sun=GetMainLight(TransformWorldToShadowCoord(p));
                half d=saturate(dot(n,sun.direction));
                half3 light=lerp(half3(.32,.26,.28),half3(.60,.64,.79),n.y*.5+.5);
                light+=sun.color*sun.shadowAttenuation*(.5*d+.2*smoothstep(.18,.25,d));
                light+=half3(1,.46,.13)*(warm(p,float3(-1.18,1.55,4.25))+warm(p,float3(-4.75,1.54,4.25))+.6*warm(p,float3(8.3,1.55,4.25)));
                half3 c=i.tint.rgb*(light+i.tint.a*1.75);
                if(i.uv.x>=0) c*=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv).rgb;
                float2 paper=p.xy+p.z*float2(.46,.87);
                c*=.94+.085*noise(paper*15)+.06*(grain-.32);
                c*=.66+.34*smoothstep(.03,.26,abs(dot(n,view)));
                if(i.uv.x < -1.5 && n.y>.65)
                {
                    float2 q=p.xz;
                    float wet=noise(q*2.8)*.48+noise(q*13)*.32+grain*.2;
                    float x=p.x-.5095*p.z+(wet-.5)*.47;
                    float3 glow=float3(1,.44,.115)*(exp(-6*abs(x+3.22))+exp(-7*abs(x+6.75))+exp(-8*abs(x-5.94)));
                    glow+=float3(.95,.08,.02)*_RainSale*exp(-8*abs(x+1.61))*step(q.y,1.6);
                    glow+=float3(.3,.52,1)*exp(-3.3*abs(x-1.12));
                    c+=glow*wet*wet*.96+float3(.126,.158,.231)*wet*wet;
                    float2 cell=q*2.4;
                    float phase=frac(_Time.y*1.52+hash(floor(cell)));
                    float ring=abs(length(frac(cell)-.5)-.34*phase);
                    c+=(1-smoothstep(.014,.043,ring))*(1-phase)*.34*step(.71,hash(floor(cell)+21));
                }
                return half4(c/(.99+.24*c),1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
    }
}
