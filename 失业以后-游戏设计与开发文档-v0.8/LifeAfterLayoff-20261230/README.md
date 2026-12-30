# 失业以后 · NewLife 开发资料

2026-12-30 本地归档。请保留原 ZIP，在新目录完整解压后开始工作。文档、预览和源文件采用相对路径。后续改动建议保存在工作副本中，每次发布单独保存新的版本。

## 从这里开始

- [场景索引](SCENES.md) 可按中文场景名打开 25 个 Blender 源文件、底图和最终成图。正式方向以 [C2＋C3 早餐铺](Blender/Style/C2-C3-Morning.blend)、[小院](Blender/Qingxi/01-Courtyard.blend)和[河畔](Blender/Qingxi/02-Riverside.blend)为参照。Style 下另有四份早期探索。
- [后续决策](DECISIONS.md) 覆盖 D36–D76，含修订和暂缓项。结合 [12 月 28 日本地设计原稿](LifeAfterLayoff/失业以后-游戏设计与开发文档.md) 阅读，发生冲突时以补充中后确认的设计为准。
- [青溪镇双版本图册](LifeAfterLayoff/Qingxi/index.html) 可以离线打开。[青溪总览](LifeAfterLayoff/Qingxi/Overview.jpg)、[南川总览](LifeAfterLayoff/Nanchuan/Overview.jpg)和[早期风格对照](LifeAfterLayoff/Compare.html)也已保留。
- [单人 MVP 摘要和原始链接](MVP.md) 单独保存。在线页面需要登录，未能获取最新全文。原本地稿仅 D01–D08 单列编号，未用推测填充云端 D09–D35。当前目录未发现团结引擎项目，此包不含引擎工程、存档或可执行游戏。

## 打开和编辑

推荐 Blender 4.5.3 LTS。直接打开 Blender 目录下的 .blend 即可，无需 Python。文件从现有脚本重新建模并保存，含正交相机、灯光、材质和场景所用图像纹理。默认使用 Cycles CPU，渲染输出目录设置为工程旁的 output。按小键盘 0 切换相机，视图右上角的叠加层按钮用于切换叠加显示。用 F12 渲染后从图像菜单另存。

单个文件包含大量基础物件。部分草木合并为网格，重复物件可能共享网格数据。修改一个物件前可按需将网格转为单用户。人物没有动作绑定，街区没有游戏碰撞、寻路和交互逻辑。制作引擎资产时仍需按玩法拆分与优化。

最终 PNG 的描线、纸纹、部分蒸汽、发光和交互 UI 在 Blender 之外合成。F12 得到的是底图。需要还原成图时，在工作副本中按原底图尺寸保存为对应 PNG，再执行下方的后期脚本。画面取景变化时同步调整提示框及特效的坐标。手工编辑 .blend 后请另存版本，脚本不会自动读取这些修改。

## 可选的脚本工作流

仅从脚本重建或做后期时需要。使用 Windows x64、Python 3.11 和 [依赖版本](requirements.txt)。原环境为 Python 3.11.15。中文招牌使用系统字体 msyhbd.ttc 和 simhei.ttf，需安装 Windows 中文字体。压缩包没有附带操作系统字体、虚拟环境、软件安装包、日志、试渲图或嵌套的重复 ZIP。

从解压后的项目根目录执行以下 PowerShell 命令。第一条校验仅比对归档初始状态，修改文件后校验值自然会变化。

```powershell
py -3.11 verify.py
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scenes.py list
.\.venv\Scripts\python.exe scenes.py check
.\.venv\Scripts\python.exe scenes.py rebuild Qingxi/01-Courtyard
```

[scenes.py](scenes.py) 的 rebuild 命令将新文件写入 Rebuilt，已有同名文件时停止，避免覆盖手工编辑。省略场景名会重建全部。只想改场景时可直接打开 .blend。

**以下后期命令会更新工作副本内的同名图片。** 原图保存在 ZIP 中。脚本依赖当前目录结构，需在根目录运行，建模片段不能单独运行。

| 对象 | 原始建模入口与参数示例 | 后期入口与参数 |
|---|---|---|
| 青溪 01、02 | renders/qingxi/scene.py yard | renders/qingxi/finish_qx.py yard river |
| 青溪 03–14 | renders/qingxi/run.py field | renders/qingxi/album.py field，省略 field 处理全部新增图 |
| 青溪图册 | 使用全部 28 张成图 | renders/qingxi/pack.py |
| 南川 6 景 | renders/nc.py room | renders/nc_grade.py |
| 正式基准 | renders/c23scene.py c23 | renders/paint_c23.py |
| 早期探索 | street.py pixel | finish.py pixel ink toy real |

例如，只处理稻田底图可运行 `.\.venv\Scripts\python.exe renders/qingxi/album.py field`。常用键名见 [场景索引](SCENES.md) 的建模文件列。无需运行旧队列 queue.py 或重生成脚本 make_c23.py。

## 备份与恢复

保留 ZIP 和同名 .sha256 文件。上传后下载到新位置，使用 `Get-FileHash -Algorithm SHA256 .\LifeAfterLayoff-20261230.zip` 比对旁边的校验值，完整解压再运行 verify.py。MANIFEST.sha256 逐项记录包内文件，清单自身由外层 ZIP 校验覆盖。
