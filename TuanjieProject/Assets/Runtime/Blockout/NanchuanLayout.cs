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

        readonly MorningStreet street;

        public NanchuanLayout(Transform root, Material material, MorningStreet street)
        {
            this.street=street;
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
            MorningObstacles();
            // Roof parapets and tanks are visible from the north alley.
            foreach(float x in new[] {-3.87f,3,10.14f})
            {
                float width=x<0 ? 7.1f : x<5 ? 6.5f : 6.08f;
                float z=x>5 ? 9.45f : 9.22f;
                m.Box(x,11.09f,z,width,.16f,6.24f,Trim);
                for (int sign=-1;sign<=1;sign+=2)
                    m.Box(x,11.28f,z+sign*3.04f,width,.38f,.15f,Ivory);
                m.Box(x+.85f,11.57f,z+1.14f,2,.86f,1.9f,Stone);
                for(int i=-1;i<=1;i++)
                    m.Round(x-1.88f,11.57f,z+i*1.1f,.88f,.95f,.88f,0x97a6a6);
            }
            Flush("南川路 · 屋顶");
            South();
            Flush("便利店 · 公园");
            for (int i=-3;i<=3;i++)
            {
                float x=i*10;
                if (i == 0) Tree(-4.2f,.08f,5);
                else if (i == 1) Tree(15.4f,.08f,6);
                else Tree(x-.6f,.05f,i+5);
                Tree(i==1 ? 10 : x-2,-9,i+8);
                Tree(x,31,i+7);
                Tree(x+1,-32,i+6);
            }
            Tree(-16,12,1);
            Tree(17,16,3);
            Tree(21,-15,6);
            Tree(28,-22,5);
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
            m.Box(0,-.04f,-4.5f,80,.08f,7,0x69717f);
            for (int i=-19;i<20;i++)
                if (i<1 || i>3) m.Box(i*2,.008f,-4.5f,1.1f,.01f,.09f,0xffdf88);
            for (int i=0;i<12;i++)
                m.Box(4,.009f,-7.57f+.56f*i,3,.014f,.29f,Ivory);
            for (int side=0;side<2;side++)
            {
                float edge=side==0?-1:-8, dir=side==0?1:-1;
                m.Box(0,-.026f,edge+3*dir,80,.07f,6,0xd1c2ad);
                for (int i=-40;i<40;i++)
                    m.Box(i+.49f,.036f,edge+dir*.1f,.965f,.068f,.2f,Ivory);
                for(int i=0;i<5;i++)
                    m.Box(0,.013f,edge+dir*(i+1),80,.006f,.018f,0x998977);
                for(int i=-19;i<20;i++)
                    m.Box(i*2,.013f,edge+dir*3,.018f,.006f,5.95f,0x998977);
                m.Box(0,.022f,edge+dir*1.92f,80,.016f,.28f,0xe5c489);
                for (int i=-40;i<40;i++)
                    for (int j=-1;j<=1;j++)
                        m.Box(i+.5f,.032f,edge+dir*1.92f+j*.087f,.9f,.011f,.034f,0xf0c379);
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
            m.Box(x,(bottom+top)/2,front+depth/2,width,top-bottom,depth,0xe0c79f);
            m.Box(x,top+.11f,front+depth/2,width+.35f,.22f,depth+.35f,Ivory);
            m.Box(x,top+.24f,front+depth/2,width-.45f,.06f,depth-.45f,Trim);
            for(int f=0;f<floors;f++)
            {
                float y=bottom+f*2.8f+1.4f;
                for (int side=-1;side<=1;side+=2)
                    street.Balcony(x+side*width*.25f,y-1.24f,front,width*.49f);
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
            m.Box(x,2.83f,front-1.32f,3.4f,.72f,.25f,Teal,0,index==0?4:10);
            m.Box(x,.05f,front-.45f,2.6f,.1f,.86f,Ivory);
            for (int s=-1;s<=1;s+=2)
                m.Box(x+s*1.25f,1.25f,front-1.2f,.16f,2.5f,.16f,Trim);
            Block(x,front-.57f,2.7f,1.35f);
        }

        void MorningObstacles()
        {
            // Align footprints with the Blender set, leaving the through lane along the tactile paving.
            Block(2.92f,9.35f,20.7f,6.8f);
            Block(2.34f,5.3f,3.86f,2.04f);
            Block(5.48f,3.7f,.82f,.57f);
            Block(.62f,2.98f,1.06f,1.06f);
            Block(-1.67f,2.87f,1.13f,1.13f);
            Block(-2.81f,3.93f,.87f,.6f);
            Block(-.37f,.97f,.23f,.24f);
            Block(-.82f,4.38f,2.38f,1.46f);
            Block(-4.1f,2.23f,1.8f,.56f);
            Block(6.32f,5.3f,.8f,1.23f);
            Block(7.51f,3.4f,2.12f,.77f);
            Block(9.47f,4f,.53f,.47f);
            Block(13.57f,.28f,.25f,.26f);
            Block(11.38f,5.07f,3.22f,1.7f);
        }

        void Tree(float x,float z,int seed)
        {
            street.Tree(x,z,seed);
            Block(x,z,.59f,.59f);
        }

        void South()
        {
            Block(4,-19,9,7);
            m.Box(4,1.57f,-19,9,3.14f,7,Ivory);
            street.Market();
            m.Box(4,2.84f,-15.05f,5.5f,.64f,.06f,Teal,0,3);
            m.Box(4,3.23f,-19,9.36f,.24f,7.32f,Teal);
            m.Box(1.65f,3.7f,-16.39f,4.24f,1.17f,.15f,Teal,48,3);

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
