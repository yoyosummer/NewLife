using System.Collections.Generic;
using UnityEngine;

namespace NewLife.Blockout
{
    internal sealed class NanchuanLayout
    {
        const int Ivory=0xf4f0e3, Stone=0xd7d4c8, Trim=0xa7aca7, Window=0x718388,
            Teal=0x35766f, Red=0xc65c3e, Gold=0xe8aa4d, Slate=0x425963;
        public readonly List<Bounds> Obstacles = new List<Bounds>();
        readonly Material material;
        readonly Transform root;
        ModelParts m;

        public NanchuanLayout(Transform root, Material material)
        {
            this.root=root;
            this.material=material;
            m=new ModelParts(false);
            Ground();
            Flush("南川路 · 80m");
            Apartments(-13,20,12,4,0);
            Apartments(-1,20,10,3,1);
            Apartments(12,20,14,3,1);
            Apartments(-26,16,13,3,2);
            Apartments(29,17,15,4,0);
            Apartments(-25,5,14,2,1);
            Apartments(29,5,14,2,2);
            Flush("南川里 · 住宅");
            Shop(-3,1,Teal);
            Shop(3,0,Red);
            Shop(9,2,Slate);
            Stall();
            Flush("早点铺 · 北侧商铺");
            South();
            Flush("便利店 · 公园");
            for (int i=-3;i<=3;i++)
            {
                float x=i*10;
                Tree(i==1 ? 11.6f : x-.6f,.05f,i+5);
                Tree(i==1 ? 10 : x-2,-9,i+8);
                Tree(x,31,i+7);
                Tree(x+1,-32,i+6);
            }
            Tree(-16,12,1);
            Tree(17,16,3);
            Tree(21,-15,6);
            Tree(28,-22,5);
            Flush("街树");
        }

        void Flush(string title)
        {
            m.Finish(title,root,material);
            m=new ModelParts();
        }

        void Block(float x,float z,float w,float d) =>
            Obstacles.Add(new Bounds(new Vector3(x,.5f,z),new Vector3(w,3,d)));

        void Ground()
        {
            m.Box(0,-.35f,0,80,.64f,80,Stone);
            m.Box(0,-.04f,-4.5f,80,.08f,7,0x919b9c);
            for (int i=-19;i<20;i++)
                if (i<1 || i>3) m.Box(i*2,.008f,-4.5f,1.1f,.01f,.09f,0xffdf88);
            for (int i=0;i<12;i++)
                m.Box(4,.009f,-7.57f+.56f*i,3,.014f,.29f,Ivory);
            for (int side=0;side<2;side++)
            {
                float edge=side==0?-1:-8, dir=side==0?1:-1;
                m.Box(0,-.026f,edge+3*dir,80,.07f,6,0xe8e4d9);
                for (int i=-40;i<40;i++)
                    m.Box(i+.49f,.036f,edge+dir*.1f,.965f,.068f,.2f,Ivory);
                for(int i=0;i<5;i++)
                    m.Box(0,.013f,edge+dir*(i+1),80,.006f,.018f,0xc4c4bb);
                for(int i=-19;i<20;i++)
                    m.Box(i*2,.013f,edge+dir*3,.018f,.006f,5.95f,0xc4c4bb);
                m.Box(0,.022f,edge+dir*1.6f,80,.016f,.28f,0xe5c489);
                for(int i=-3;i<4;i++)
                {
                    float x=i*11;
                    if(side==1)x-=3;
                    m.Box(x,.05f,edge+dir*.16f,.22f,.1f,.24f,Slate);
                }
            }
            for (int i=0;i<15;i++)
                m.Box(-13,.002f,4.46f+i*.94f,2.8f,.02f,.91f,0xe7e5d9);
            for(int i=-3;i<=3;i++)
            {
                m.Box(-8,.005f,9+i*1.4f,3.7f,.02f,1.35f,0xe4e0d3);
                m.Box(14,.005f,9+i*1.4f,3.7f,.02f,1.35f,0xe4e0d3);
            }
            for(int s=-1;s<=1;s+=2)
            {
                m.Box(s*39.9f,.23f,0,.2f,.46f,80,Trim);
                m.Box(0,.23f,s*39.9f,80,.46f,.2f,Trim);
            }
        }

        void Floors(float x,float bottom,float front,float width,int floors,float depth)
        {
            float top=bottom+floors*2.8f;
            m.Box(x,(bottom+top)/2,front+depth/2,width,top-bottom,depth,0xeae7dc);
            m.Box(x,top+.11f,front+depth/2,width+.35f,.22f,depth+.35f,Ivory);
            m.Box(x,top+.24f,front+depth/2,width-.45f,.06f,depth-.45f,Trim);
            int count=Mathf.FloorToInt(width/2.7f);
            for(int f=0;f<floors;f++)
            {
                float y=bottom+f*2.8f+1.4f;
                for(int i=0;i<count;i++)
                {
                    float a=x+width*((i+.5f)/count-.5f);
                    m.Box(a,y,front-.05f,1.59f,1.49f,.14f,Ivory);
                    m.Box(a,y,front-.14f,1.42f,1.32f,.06f,Window);
                    m.Box(a,y,front-.19f,.055f,1.32f,.04f,Stone);
                    m.Box(a,y-.72f,front-.21f,1.76f,.1f,.42f,Ivory);
                    if ((i+f)%3==0)
                    {
                        m.Box(a+.9f,y-.38f,front-.25f,.61f,.46f,.42f,Stone);
                        m.Box(a+.9f,y-.38f,front-.47f,.46f,.32f,.03f,Trim);
                    }
                }
                for(int i=0;i<3;i++)
                    m.Box(x+width/2+.02f,y,front+1.5f+2.35f*i,.08f,1.34f,1.25f,Trim);
            }
        }

        void Apartments(float x,float front,float width,int floors,int index)
        {
            Block(x,front+4,width,8);
            Floors(x,2.8f,front,width,floors-1,8);
            m.Box(x,1.4f,front+4,width,2.8f,8,Stone);
            for(int i=-1;i<=1;i++)
            {
                m.Box(x+i*width*.32f,1.15f,front-.05f,1.8f,2.3f,.15f,Window);
                m.Box(x+i*width*.32f,1.15f,front-.14f,.065f,2.3f,.05f,Ivory);
            }
            m.Box(x,2.55f,front-.67f,3.6f,.25f,1.45f,Ivory);
            m.Box(x,3.12f,front-.25f,3.1f,.84f,.25f,Teal,0,index==0?4:10);
            m.Box(x,.05f,front-.45f,2.6f,.1f,.86f,Ivory);
            for (int s=-1;s<=1;s+=2)
                m.Box(x+s*1.25f,1.25f,front-1.2f,.16f,2.5f,.16f,Trim);
            Block(x,front-.57f,2.7f,1.35f);
        }

        void Shop(float x,int sign,int accent)
        {
            Block(x,9,6,8);
            Floors(x,3.5f,5,6,2,8);
            m.Box(x,1.75f,9.18f,6,3.5f,7.64f,Stone);
            m.Box(x,1.25f,5.31f,5.6f,2.5f,.14f,Slate);
            for(int s=-1;s<=1;s+=2)
                m.Box(x+2.85f*s,1.35f,5.1f,.26f,2.7f,.6f,Ivory);
            m.Box(x,3.04f,5,5.88f,.92f,.36f,accent);
            m.Box(x,3.04f,4.8f,4.5f,.92f,.07f,accent,0,sign);
            for(int i=0;i<16;i++)
            {
                int stripe=i%4==0 ? Ivory:accent;
                m.Box(x-2.8125f+i*.375f,2.36f,4.51f,.375f,.10f,1.28f,stripe,-19);
                m.Box(x-2.8125f+i*.375f,2.10f,3.911f,.375f,.16f,.07f,stripe);
            }
            if(sign!=2)
            {
                Block(x,4.92f,4.6f,.86f);
                m.Box(x,.48f,4.95f,4.6f,.96f,.86f,accent,0,sign==0?6:-1);
                m.Box(x,1,4.95f,4.78f,.10f,.98f,Ivory);
                for(int i=-2;i<=2;i++)
                {
                    float a=x+i*.83f;
                    if(sign==0)
                    {
                        m.Round(a,1.16f,4.85f,.64f,.22f,.64f,0xd4ac73);
                        for(int j=-1;j<=1;j++)
                            m.Round(a+j*.17f,1.32f,4.81f+(j==0?.1f:0),.2f,.19f,.2f,Ivory,true,7);
                    }
                    else
                    {
                        m.Box(a,1.14f,4.9f,.78f,.21f,.68f,Trim);
                        for(int j=0;j<6;j++)
                            m.Round(a+(j%3-1)*.22f,1.29f,4.77f+j/3*.25f,.24f,.23f,.24f,
                                i%2==0?Gold:0x92aa77,true,6);
                    }
                }
            }
            else for (int i=0;i<3;i++)
                m.Round(x-1.9f,.15f+i*.26f,5,.9f,.23f,.9f,Window);
        }

        void Stall()
        {
            m.Box(5.48f,.62f,3.55f,.92f,1.19f,.13f,Stone,-8);
            m.Box(5.48f,.76f,3.45f,1.04f,.48f,.07f,Red,-8,5);
            m.Box(5.48f,.55f,3.85f,.78f,1.1f,.09f,Stone,14);
            Block(5.48f,3.7f,.82f,.57f);
            m.Round(.62f,.75f,2.98f,1.04f,.09f,1.04f,0xe3bf8b);
            m.Round(.62f,.38f,2.98f,.16f,.76f,.16f,Slate);
            Block(.62f,2.98f,1.06f,1.06f);
            for(int i=-1;i<=1;i+=2)
            {
                m.Round(.62f,.23f,2.98f+i*.83f,.47f,.46f,.47f,Red);
                Block(.62f,2.98f+i*.83f,.46f,.46f);
            }
            m.Box(-6.7f,2.26f,5.3f,1.28f,.55f,.13f,Teal,0,8);
            m.Box(-6.15f,1.1f,5.3f,.09f,2.2f,.09f,Slate);
            Block(-6.16f,5.3f,.18f,.18f);
        }

        void Tree(float x,float z,int seed)
        {
            m.Box(x,.055f,z,1.2f,.09f,1.12f,Trim);
            m.Round(x,1.46f,z,.29f,2.93f,.29f,0x88796a);
            Block(x,z,.59f,.59f);
            for(int i=0;i<5;i++)
            {
                float a=seed+i*2.4f;
                m.Round(x+Mathf.Cos(a),3.07f+(i%2)*.55f,z+Mathf.Sin(a),
                    2.53f,2.28f,2.45f,i%2==0?0xa1b4a2:0x879f92,true,7);
            }
            m.Round(x,4.13f,z,2.75f,2.19f,2.73f,0xb2c4a5,true,8);
        }

        void South()
        {
            Block(4,-19,9,7);
            m.Box(4,1.57f,-19,9,3.14f,7,Ivory);
            m.Box(4,1.28f,-15.44f,8.2f,2.56f,.15f,Window);
            m.Box(4,2.73f,-14.96f,9.35f,.2f,1.43f,Teal);
            m.Box(4,3.23f,-19,9.36f,.24f,7.32f,Teal);
            m.Box(1.65f,3.7f,-16.39f,4.24f,1.17f,.15f,Teal,48,3);
            for(int i=-2;i<=2;i++)
                m.Box(4+i*1.78f,1.5f,-15.28f,.1f,3,.18f,Teal);
            m.Box(-6,2.4f,-12.37f,4.6f,.16f,1.52f,Teal);
            m.Box(-6,1.07f,-12.85f,4.48f,2.16f,.16f,Trim);
            m.Box(-6,1.45f,-12.72f,3.5f,.73f,.12f,Teal,0,7);
            Block(-6,-12.85f,4.48f,.24f);
            for(int i=-2;i<=2;i++)
                if(i!=0) Apartments(i*15,-24,11,2,1);
            m.Box(22,.01f,-16,21,.08f,12,0xc1cdb6);
            for(int i=0;i<3;i++)
            {
                float x=14+6*i;
                m.Box(x,.43f,-14,2.2f,.18f,.54f,0xb8a58b);
                m.Box(x,.69f,-13.73f,2.2f,.62f,.11f,0xb8a58b);
                Block(x,-14,2.2f,.57f);
            }
            m.Box(15,1.13f,-11,2.25f,.66f,.12f,Teal,0,9);
            m.Box(15,.45f,-11,.12f,.9f,.12f,Slate);
            Block(15,-11,.15f,.15f);
        }
    }
}
