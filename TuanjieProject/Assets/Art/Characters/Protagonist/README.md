# 主角 3D 模型（Protagonist）

基于项目同级目录 `失业以后-游戏设计与开发文档-v0.8/02-美术基准与场景图集.md` 与效果图 `C2-C3-Morning.png`、`Nanchuan/01-room.png` 制作。

流程：Seedream 5.5 九宫格四向设定图 → 裁出正/左/背/右四向视图 → Rodin Gen-2.5 高精度多视图网格（`tier=Gen-2.5-Extreme-High`）→ `unirig_rig` 绑定 Mixamo 骨架并带 3 个预设动作 → Unity Humanoid 导入 + AnimatorController + 预制体 → 运行时替换 `WalkerModel`。

## 造型要点

- 约 4.5 头身，圆润的定格动画 / 微缩纸模玩具质感
- 深棕蓬松短发；完整五官：深棕眉毛、带高光的深色大眼睛、小巧鼻子、微笑嘴型、双耳
- 芥末黄连帽外套（兜帽边缘/袖口橙色饰边、前襟纽扣与口袋），深蓝卷边长裤，白/藏青/橙运动鞋
- 深蓝双肩包背在身后（橙色扣带，正面只露两条肩带）
- 脚下定位圈（`WalkerModel` 里的 `halo`）继续由运行时生成，不包含在模型内

## 文件清单

| 文件 | 说明 |
|---|---|
| `Protagonist.fbx` | 静态高精度源模型（500,000 三角面，无骨骼） |
| `Protagonist_Rigged.fbx` | 绑骨 + 动画版本：52 根骨骼、500,000 三角面，内嵌 3 个 Humanoid 片段 |
| `Protagonist_Walk.anim` | 独立 Humanoid 行走片段（1.03 s，原地循环），从预设 `human_000089` 提取；控制器 `Walk` 状态使用它，而不是 FBX 内的 `walk_forward` |
| `Protagonist.controller` | AnimatorController：`Idle` / `Walk` / `Run` 三状态 + `Speed` 参数（`Walk` → `Protagonist_Walk`） |
| `Protagonist.prefab` | 主预制体：高 1.70 m、脚底 y=0、朝向 +Z，含 Animator |
| `Protagonist.mat` | URP/Lit 材质（BaseMap / Normal / MetallicSmoothness） |
| `Textures/*` | 2048 PBR 贴图（Diffuse / Normal / MetallicSmoothness / 原始 Metallic、Roughness） |
| `Concept/Protagonist_9Grid_v2.png` | Seedream 5.5 九宫格设定图（2048×2048） |
| `Concept/Protagonist_View_*.png` | 正 / 左 / 背 / 右参考视图 |
| `Concept/Protagonist_UnityPreview.png` | 骨架预制体四向资产预览（正面/右/顶/斜视） |
| `Concept/Protagonist_ModelPreview.png` | 高精度静态版正面大图（上一阶段） |
| `Concept/Protagonist_Gameplay_Walk.png` / `_Run.png` | 游戏内实拍帧（替换行走片段后的行走 / 奔跑，近距离放大裁切） |
| `../../Runtime/Blockout/Resources/Protagonist.prefab` | 运行时副本（由 `ProtagonistSetup` 菜单同步生成，供 `Resources.Load` 使用） |
| `Assets/Editor/ProtagonistSetup.cs` | 菜单 **NewLife → Art → 配置主角模型（材质与预制体）**，可重复执行 |
| `Recordings/ProtagonistWalkFinal_Gameplay.mp4` / `_Close.mp4` | 替换行走片段后的 Play Mode 实拍（各 7 s，行走 → 奔跑）：游戏默认视角 / 近距离低俯角 |
| `Recordings/ProtagonistWalkZoom.mp4`、`WalkCompare.mp4` | 上一阶段实拍：旧 Walk 的 Idle → Walk → Run → Idle；候选行走片段对比 |

## 骨架与动画

- 绑定：Mixamo 骨架 52 根骨骼（含双手手指）；Unity `animationType=Humanoid`，`avatar.isValid && avatar.isHuman == true`
- 网格：416,156 顶点 / 500,000 三角面 / 1 SubMesh / 52 骨骼（Import 前原始 403,160 顶点，Unity 按 UV/权重拆分）
- 片段（均 30 fps、原地循环、`loopTime=true`）：
  | 状态 | 来源预设 | 时长 |
  |---|---|---|
  | Idle | `human_000090`（Standing idle） | 8.33 s |
  | Walk | `human_000089`（walking），提取为独立 `Protagonist_Walk.anim` | 1.03 s |
  | Run | `human_000226`（run forward） | 2.93 s |
- `Protagonist_Rigged.fbx` 内仍保留原 `walk_forward`（`human_000260`，4.03 s）片段，但控制器不再使用：实测它行走时头部前倾 25–30°、手臂摆幅很小，表现为"低头走路"；`human_000089` 头部前倾仅 5.8–12.8°、手臂摆动真实。`ProtagonistSetup` 重建控制器时优先加载 `Protagonist_Walk.anim`，缺失才回退到 FBX 内的 `Walk`
- 根位移：`Animator.applyRootMotion=false`，Humanoid 根运动不应用到角色，角色位置完全由 `StreetNavigation` 驱动（已实测 Walk 无前向漂移）
- 自然步速实测：Walk ≈ 1.56 m/s（支撑相中位 1.56、p25 1.48）、Run ≈ 3.23 m/s；运行时按 `speed / 1.56`（Walk，钳制 0.4–1.6）、`speed / 3.2`（Run，钳制 0.5–1.8）缩放 `Animator.speed`，减少滑步（街速 2.5 m/s 时 Walk 倍率 1.60，4.5 m/s 时 Run 倍率 1.41）
- 状态切换：`Speed > 3.4 → Run`，`Speed > 0.05 → Walk`，`Speed < 0.05 → Idle`（过渡 0.12 s）

## 预制体参数

- 渲染包围盒：0.838 × 1.700 × 0.698 m（静姿/绑定姿态采样），脚底 y=0，水平居中，朝向 +Z
- `Model` 子节点缩放 0.9031、位移 (0.0197, 0, -0.0245)（用于对齐 1.70 m 与脚底）
- `SkinnedMeshRenderer.updateWhenOffscreen=true`；`Animator.cullingMode=AlwaysAnimate`

## 游戏接入

- `WalkerModel.cs` 重写为：`Resources.Load<GameObject>("Protagonist")` 实例化，挂在 `NanchuanWalk` 根节点下（对象名仍为「黄外套」）；保留原 `ModelParts` 生成的双圈「脚下定位圈」
- `WalkerModel.Pose(point, delta, dt)`：按移动方向转向、设置位置、根据实际速度设置 Animator `Speed` 参数与播放倍率；`NanchuanWalk` 调用方式未改
- 旧的程序化方块角色（方块/圆柱拼的 `ModelParts` 人物）代码已从 `WalkerModel.cs` 移除

## 已验证（Play Mode，替换行走片段后复验）

- 状态切换实测（路线跟随驱动）：`Idle → Walk → Run → Idle`，Walk 阶段 439 帧全部播放 `Protagonist_Walk`，各阶段无残留过渡
- 行走姿态（颈→头向量相对竖直的前倾角）：Walk 平均 9.5°（5.8–12.8°），Idle 14.7°，Run 34.1°；Walk 躯干前倾 -2.7°～-0.4°（直立），不再低头
- 手臂摆动：Walk 左右手高度差最大 0.16 m、前后差最大 0.45 m，摆动真实可见
- 步频匹配：2.5 m/s 时 `animator.speed=1.60`，4.5 m/s 时 `1.41`，与实测自然步速一致
- 角色位置与 `Navigation.Position` 每帧一致（最大偏差 0.00 m），无根位移漂移
- 脚底接地：Idle 脚 y≈0.19（含 NavMesh 面高 0.045），Walk 最低 0.18、Run 最低 0.20，无穿地
- 游戏内实拍（`Recordings/ProtagonistWalkFinal_Gameplay.mp4`、`_Close.mp4`）与抽帧确认：行走时抬头、躯干直立、双臂摆动；奔跑前倾更大。模型、贴图、五官、背包方向正确
- 控制台 0 个 error；Humanoid avatar 有效

## 尚未验证 / 后续

- 尚未重新打包 Mac 构建验证（Resources 预制体随包加载，未新打 `Builds/`）
- 现有 500,000 面蒙皮网格仍在游戏内使用，帧率/性能未做压测；如需优化可降面/LOD
- Humanoid 导入时有一条 animation import warning（未读到详情），但 avatar、动画采样与实机播放均正常，留待观察
- Run 片段（`human_000226`）奔跑时头部前倾约 34°、躯干前倾 10–19°，属跑步的正常前倾，本次未改动
- 尚未做点击寻路时的手指/交互动作、坐下等专属动画（目前只有 Idle / Walk / Run）
