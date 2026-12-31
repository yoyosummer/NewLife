# 雨街 · 新版黄外套

[新旧拖动对照](对比.html) · [Mac 试玩](../../Builds/C4Hero/NewLifeRain.app) · [9 秒走跑录像](Street.mp4) · [默认机位](Default.jpg) · [递伞近景](Offer.jpg) · [Blender 原件](../../Tools/C4Hero/C4Hero.blend)

打开 [RainStreet.unity](../../Assets/Scenes/RainStreet.unity) 并进入 Play。WASD 或左键移动，Shift 跑步，滚轮缩放，Tab 查看递伞定姿，R 重置。编辑状态保留场景原始摆位，清晨场景继续使用旧主角。

## 本轮做了什么

- 按 C4 原图用 [Blender 生成脚本](../../Tools/C4Hero/model.py) 建立网格、五官、头发、衣褶、背包、鞋、顶点颜色及 21 根骨骼。角色约 5.2 头身，8,300 顶点、16,040 个三角面，单一蒙皮网格。保留原模型作为对照。
- [FBX 和材质](../../Assets/Art/Characters/C4Hero) 通过 [C4Hero 预制体](../../Assets/Runtime/Blockout/Resources/C4Hero.prefab) 接入。专用 URP 着色器实现分段明暗和细色轮廓。沿用原工程的 Humanoid 待机、行走、跑步片段与控制器。未额外采购或下载人物素材。
- Tab 使用同一预制体的另一实例，按 [C4Offer](../../Assets/Runtime/Rain/C4Offer.cs) 将右手对准原第 14 帧折伞并固定姿势。顾客、车辆、伞仍为静态陈设。没有指骨逐节握持、连续交接、成交或库存逻辑。

## 实测

团结 1.11.3，URP，Apple M5，Metal。使用工作树工程副本运行 EditMode 测试，进入 Play 后采集。旧版来自同机位上一次雨街复测。[15 项测试](NewLifeTests.xml)通过，含新增的 [C4HeroTests](../../Assets/Tests/Editor/Blockout/C4HeroTests.cs)。

- 1920×1080 默认正交尺寸 4.275。待机网格投影约 213 px，同帧开关蒙皮渲染器的差分范围约 226 px，后者可能包含阴影、轮廓和抗锯齿边缘。两种测量均落在 210～230 px 的试摆范围。详见[采样记录](Metrics.txt)。
- [720p](Small.jpg)、[近景](Near.jpg)、[侧后方](View27.jpg)、[正面](View207.jpg)、[行走](Walk.jpg)、[跑步](Run.jpg) 与 [Tab 预览](Sale.jpg)。View 系列使用检查镜头，玩家可用的最近档见 Near。9 秒录像由 216 帧引擎渲染图按 24 fps 合成，不能据此推断实机帧率。
- 动画状态、预制体复用、手腕位置、左手放下、导航和切换已检查。近距离仍可见束状发梢、袖口和手指的几何轮廓。未做多人性能压测或逐帧穿插验收。此前站棚内路人的遮挡表现未改动。

## 重新生成

1. 如有手工修改，先另存 Blender、FBX 和预制体。从团结工程根目录以带有 bpy 4.5.3 的 Python 3.11 运行 `python3 Tools/C4Hero/model.py`，将重新生成源模型和 FBX。导入后用 **NewLife → Art → 重建 C4 黄外套预制体**。
2. 如更新摊位，运行 `python3 Tools/Rain/export.py` 和 `python3 Tools/Rain/export.py --counter`。后者去掉原少年的网格，保留顾客和伞。两份网格共用店招与价牌 UV。若移动折伞，须复核 Grip 坐标和站位。
3. 团结命令行运行 `-runTests -testPlatform EditMode -assemblyNames NewLife.EditorTests -heroCapture -heroMovie`。测试用图形设备生成 Hero 目录，在 macOS 上运行 `swift Tools/C4Hero/Movie.swift` 合成视频。菜单构建默认写入 Builds/RainStreet，本次新版构建单独存放在 Builds/C4Hero。
