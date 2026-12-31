# 《失业以后》团结引擎工程

在团结 Hub 选择本目录，打开 [南川场景](Assets/Scenes/Nanchuan.unity)，点击 ▶ Play 后点一下 Game 视图。编辑状态只显示相机与方向光。进入 Play 后，`NanchuanWalk` 在场景加载时创建街区、可行走区域和黄外套角色。退出 Play 即清理。

## 南川路雨街 · C4 三维场景

团结编辑器选 **NewLife → Art → 打开南川路雨街** 或打开 [RainStreet.unity](Assets/Scenes/RainStreet.unity)。编辑状态可查看各组网格和递伞摆位，按 Play 进入独立雨天步行模式。默认构建和 Nanchuan 场景保持清晨流程。

**C4 新版主角**　[Mac 试玩](Builds/C4Hero/NewLifeRain.app) · [新旧画面对照](Reports/C4Hero/对比.html) · [走跑和递伞预览](Reports/C4Hero/Street.mp4) · [制作与验证记录](Reports/C4Hero/README.md)

[原雨街试玩包](Builds/RainStreet/NewLifeRain.app) · [步行](Reports/RainStreet/Walk.jpg) · [递伞](Reports/RainStreet/Sale.jpg) · [近景](Reports/RainStreet/Near.jpg) · [远景](Reports/RainStreet/Far.jpg) · [测试记录](Reports/RainStreet/NewLifeTests.xml)

| 操作 | 效果 |
|---|---|
| WASD 或左键点地面 | 在早餐店至站棚之间移动，Shift 加速，右键或 Esc 停止寻路 |
| 滚轮 | 固定朝向连续缩放 |
| Tab | 暂停走动，显示 C4 摆摊与递伞姿势，再按返回原位 |
| R | 回到初始位置和默认镜头 |
| T | 开关空中雨丝，保留湿地和涟漪 |

步行时使用新版 C4Hero 和 StreetNavigation。Tab 预览复用新版主角预制体，右手对准折伞。顾客、车辆和折伞保留 Blender 第 14 帧静态造型。雨丝和地面水圈由 URP 着色器实时计算。场景暂不接入存档、现金、早餐交互或卖伞交易。

[源工程](../南川路-美术预览/雨街-C4/南川路-雨天卖伞.blend) 已转成 [RainStreet.ncm](Assets/Art/Rain/RainStreet.ncm)，包含 8 组网格和内嵌店招图集。单独打开团结工程无需安装 Blender。使用 Python 3.11、bpy 4.5.3、NumPy 1.26.4 和 Pillow 11.3.0 执行 `python3 Tools/Rain/export.py` 可重新导出。保持对象名称与层级，修改街道位置后需一起校准 RainStreet.Footprints。主镜头沿用 Blender 的 27° 朝向、18.5° 俯角和 15.2 米画宽。

在 **NewLife → Art → 构建雨街试玩版 (macOS)** 可单独打包到 Builds/RainStreet。在 EditMode 运行 NewLife.EditorTests，命令行加 `-rainCapture` 可在 Shots 生成四张实测图。

## 南川路清晨 · 实时美术试玩

[打开 Mac 试玩版](Builds/Morning/NewLife.app)　·　[店前实测](Reports/Morning/Street.jpg)　·　[回家路线](Reports/Morning/Walk.mp4)　·　[测试报告](Reports/Morning/NewLifeTests.xml)

试玩版从阿婆早点门口开始。按 E 查看价格，Enter 购买，Esc 关闭，Tab 切换桌子或直接点击桌面。WASD 或点击地面移动，滚轮缩放，按住 Alt 显示互动标签。编辑器里直接运行 Nanchuan 场景仍从南川里出发。

店面、陈设、阳台和街树取自[已确认的 Blender 样片](../南川路-美术预览/南川路-阿婆早点.blend)。团结引擎使用实际网格、实时方向光阴影、动态蒸汽、遮挡淡出以及原来的可操作主角。路人与店员为静态陈设，住宅及便利店复用部分模型。离线渲染中的全局光照和描边没有逐像素复刻。

- 日常运行直接使用 Morning.ncm。导入器只在编辑器内解压网格和店招图集，运行与构建不依赖 Blender。
- 需要从现有场景重新导出时，使用 Python 3.11、bpy 4.5.3、numpy 1.26.4、Pillow 11.3.0 运行 `python3 Tools/Morning/export.py`。导出脚本根据该版场景的 part 编号划分模型，重排源物件后需核对编号及障碍区域。
- 在团结菜单选择 NewLife → Art → 构建南川路试玩版 (macOS)，会在 Builds/Morning 下构建带专用出生点的窗口版。常规构建不启用该出生点。

## 当前工程与试玩

[启动迁移后的 Mac 版](Builds/Migration/NewLife.app) · [工具和模块复用说明](Migration.md) · [12 项回归测试](Reports/Migration/NewLifeTests.xml)

使用团结引擎，工程内已包含 Luban 生成器、YooAsset 离线包、UniWindow、UI Particle 及其依赖。当前构建已在 Apple M5 上验证离线启动。修改配置后先执行 `sh Tools/generate.sh`，再用编辑器菜单 **NewLife → Build offline content** 重打内置包。运行测试时可用 `-assemblyNames NewLife.EditorTests` 只检查游戏程序集。

## 阿婆早点操作说明及迁移前版本

[打开 Mac 早餐交互版](Builds/P05/NewLife.app) · [问价画面](Reports/Breakfast/Offer.jpg) · [购买结果](Reports/Breakfast/Receipt.jpg) · [测试报告](Reports/Breakfast/NewLifeTests.xml)

保留 P0.1 的白模和移动手感。由「南川里 03」门口出发，沿浅色铺装到街边，找到红白雨棚。点击窗口、右边的招工牌或左边的小圆桌，角色会走近互动。按 WASD 可在途中接管。

- 走近后按 E 互动。Tab 切换可触及的对象，按住 Alt 显示视野内的交互标签。
- 用鼠标点击按钮或按 Enter 确认，按 Esc 或鼠标右键离开。问价、读牌和取消均免费。
- 每次启动暂给 20 元。买一个鲜肉包后应剩 18 元，随身有 1 个包子。走到小圆桌选择吃掉，数量应回到 0，现金保持 18 元。
- 目前可阅读招工牌，尚未接入应聘、正式坐姿、饱腹效果或跨次存档。返回住宅口后仍在室外。

[交互代码](Assets/Runtime/Breakfast)分为交互目标与输入、交易与物品状态、界面三部分。当前 10 项 EditMode 测试含 [3 项早餐测试](Assets/Tests/Editor/Blockout/BreakfastTests.cs)。下方复测命令附加 `-breakfastCapture` 可生成问价、交易和街景截图。

## P0.1 南川路试玩（保留旧版）

本机可直接打开 [NewLife.app](Builds/P01/NewLife.app)，使用 ⌘Q 退出。这个版本在工程副本中按 1440 × 810 窗口模式构建，包含 arm64 和 x86_64，保存在本地 Builds 目录。已在 Apple M5 上通过 macOS 签名校验和后台启动检查，日志见 `Logs/P01MacSmoke.log`。

从「南川里 03」门口出发，沿浅色铺装走到街边，往红白雨棚的阿婆早点走。沿斑马线到好邻居便利店门前，再从老周修车铺右侧绕回家。可先拉远镜头认路。当前只验证室外通行，室内、购买和招工交互留待后续阶段。

| 操作 | 效果 |
|---|---|
| WASD | 按屏幕方向走，立即接管自动寻路 |
| 按住 Shift | 加速，松开恢复步行 |
| 左键点击地面 | 寻路至青色标记，不可达时显示红色标记和提示 |
| 鼠标右键或 Esc | 取消寻路 |
| 滚轮 | 连续缩放，保持朝向 |

[住宅口](Reports/P0.1/Home.jpg) · [街口远景](Reports/P0.1/Far.jpg) · [阿婆早点](Reports/P0.1/Breakfast.jpg) · [便利店](Reports/P0.1/Store.jpg) · [按键回放](Reports/P0.1/Walk.mp4) · [任务及路线计时](../失业以后-游戏设计与开发文档/P0原型开发任务清单.md#p01)

## 开发环境

- 本机团结引擎 1.11.3（2022.3.62t20，Apple Silicon），线性颜色空间，内置 URP 14.2.0-t1。
- 本工程由团结引擎独立创建。场景、渲染资源、地图占地代码与测试从旧 UnityProject 迁入，保留资源标识。原工程及 LiftTest 不参与运行。
- `Assets/Runtime` 存放运行代码，`Assets/Tests/Editor` 存放编辑器测试。地图格子默认锁定，需先解锁才可放置物件。地图占地与角色寻路是两个独立问题。
- 固定相机俯角 34°、水平偏转 −30°，初始正交尺寸 5.11875，可缩放至 3.5～13.5。16:9 下初始水平范围约 18.2 米。
- [街区代码](Assets/Runtime/Blockout)中，`NanchuanLayout` 同时定义街景和障碍范围，`StreetNavigation` 在加载时烘焙 NavMesh，键鼠共用可走区域。`StreetStudy.shader` 根据人物与镜头的位置局部淡出前景。修改店招可编辑 `Tools/P01/Signs.swift` 后在工程根目录运行 `swift Tools/P01/Signs.swift` 重新生成文字图集。

## 首次验证（2026-12-29）

团结引擎内的 EditMode 测试全部通过。5 个 GridMapTests 覆盖边界、冲突、移动与移除。NanchuanStartupTests 进入 Play 模式并加载构建入口，检查正交相机、灯光以及 URP。首次验证在 Metal 设备上主动渲染一帧，收到相机渲染完成回调。

可在 Test Runner 选择 EditMode 下的 NewLife.EditorTests 复测。命令行复测时先关闭此工程的编辑器实例，在工程根目录运行以下命令。

```sh
mkdir -p Logs
/Applications/Tuanjie/Hub/Editor/2022.3.62t20/Tuanjie.app/Contents/MacOS/Tuanjie \
  -batchmode -projectPath "$PWD" -runTests -testPlatform EditMode \
  -testResults "$PWD/Logs/NewLifeTests.xml" -logFile "$PWD/Logs/VerifyProject.log"
```

## P0.1 复测

新增 [StreetTests](Assets/Tests/Editor/Blockout/StreetTests.cs)，与原有测试共 7 项。上述命令默认只验证逻辑。需要复现验收资料时，追加 `-p01Capture -p01Realtime`，在带图形设备的环境中运行。测试会在 `Shots/` 写入相机画面、路线距离和每帧输入，重新加载场景并用秒表按 30 Hz 回放。完成后从工程根目录运行 `swift Tools/P01/Movie.swift`，生成 15 fps 的 `Shots/Walk.mp4`。脚本回放直接驱动移动与镜头逻辑，主创已确认移动手感。

日常日志位于 Logs，阶段证据保留在 [Reports/P0.1](Reports/P0.1)。后续先用白模验证住所往返、时钟和手机等玩法，场景细化与美术验收放在功能跑通后。
