# C4Cat · M09 橘猫（V5，已接入 RainStreet 场景）

来源：C4 雨街效果图里阿婆早点木凳下的橘白猫。按《AI美术资源生成与验收标准》流程制作
（Seedream 5.5 → 四视图 → Rodin Lowpoly → Rodin quadruped 绑骨 → 回读 → V2 Walk → V3 Idle → V4 优化+接入 → V5 切换自然化）。
记录见 `Reports/C4CatV5/` 与 `Tools/C4Cat/README.md`。

## 文件

| 文件 | 说明 |
|---|---|
| `C4Cat.fbx` | 绑定 FBX：3,576 tris / 33 骨；8 clips（canine 链）：`sleeping`(1.667 loop)、`idle`(3.567 loop)、`start_walk`(0.9)、`walk_stop`(1.1)、`trans_sleeping_to_sitting`(5.0)、`trans_sitting_to_stand`(1.567)、`trans_lying_to_sitting`(2.333)、`trans_lying_to_sleeping`(2.7) |
| `Motions/C4Cat_WalkLoop.anim` | **Walk 用**：unimate walk 重采样 + 尾 0.3 s 融合 + 腿部摆动 ×2.5（seam 0，1.967 s，loop） |
| `Motions/C4Cat_WalkMotion.fbx` | unimate 原始步行（参考/派生源） |
| `Motions/C4Cat_WakeMotion.fbx` / `C4Cat_LieMotion.fbx` / `C4Cat_SleepMotion.fbx` / `C4Cat_WakeFullMotion.fbx` / `C4Cat_LieFullMotion.fbx` | 本轮尝试的 unimate 过渡/睡眠段；**未被控制器引用**（蜷卧姿态不达标，改用 canine 链） |
| `C4Cat.controller` | `Speed`(float)；**9 状态**：Idle(默认)/Wake1/Wake2/Start/Walk/Stop/Settle1/Settle2/Sleep1；12 过渡 |
| `C4Cat.prefab` | 根 `C4Cat`（CapsuleCollider r0.11 h0.32 c(0,.16,0)）→ `Model`（Animator，applyRootMotion=false，AlwaysAnimate）；脚底 y=0，+Z 朝前 |
| `C4Cat.mat` | URP/Lit；`_BaseMap=C4Cat_Diffuse`、`_BumpMap=C4Cat_Normal`、`_Metallic=0`、`_Smoothness=0.25` |
| `Textures/C4Cat_Diffuse.png` / `C4Cat_Normal.png` | 2048² BaseMap / NormalMap（Metallic/Roughness 存档未用） |

## 状态机 V5（9 状态）

参数 `Speed`（0=静止，>0.05=动）

`Idle(sleeping, 蜷卧)` → Wake1(trans_sleeping_to_sitting, 2.2x≈2.27s) → Wake2(trans_sitting_to_stand, 1.5x≈1.05s)
→ Start(start_walk 0.9s) → **Walk(WalkLoop, speed 4.9, 0.30 m/s)** → Stop(walk_stop 1.1s)
→ Settle1(trans_sitting_to_stand **-1.5x 反向**) → Settle2(trans_lying_to_sitting **-1.5x 反向**) → Sleep1(trans_lying_to_sleeping 1.8s) → Idle

- 主过渡：`Start→Walk` 目标 offset 0.67（与 start 末帧姿态最近）；`Sleep1→Idle` 0.45 s（趴睡→蜷团）
- 容错：Wake2→Idle / Start→Idle（Speed<0.05）、Stop→Wake2（Speed>0.05）
- 实测：`Idle→+0.16 Wake1→+2.32 Wake2→+3.31 Start→+4.22 Walk`；停：`+0.26 Stop→+1.15 Settle1→+2.14 Settle2→+3.61 Sleep1→+5.53 Idle`
- 边界世界空间差：睡↔坐↔站 ≤2 cm/≤12°；Walk 边界 4.9 cm/25°（0.25s 混合）；趴睡→蜷团 10.6 cm/82°（0.45s）
- 逐帧关节位移尖峰：max 1.7 cm/帧（Walk 自身）

## 场景接入

- `Assets/Scenes/RainStreet.unity` → `南川路 · 雨街 / 橘猫`：C4Cat 实例，pos (-1.90, 0, 3.05)，yaw 207°，挂 `RainCat`
- `RainCat`：wakeRadius 2.1、moveSpeed 0.30、roamOffset (0.32,0,-0.30)、restSeconds 7.5、cooldown 3、arrive 0.03；footHalfX 0.13 / footHalfZ 0.16、rebuildDistance 0.12；离开后再靠近才再次回应（armed）
- `Footprint` 随猫注册进 `RainStreet.Footprints()`（`StreetNavigation.Rebuild` 动态重建，保留玩家路线）
- 旧静态猫已从 `RainStreet.ncm` Shopfronts 组移除（2,536 tris）

## 注意

- 尚未做 E 键逗猫互动（下一轮）
- 起步前约 4.2 s（真实起身过程）；想加快可调 Wake1/Wake2 状态 speed
- 猫不在木凳搁板上（在地面）
- Start/Walk、Walk/Stop 仍带 unimate↔canine 风格差（25°/4.9cm），靠相位 0.67 + 0.25s 混合
