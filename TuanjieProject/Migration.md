# 《失业以后》工程复用说明

本次以 LiftTest 为参考，保留团结引擎项目的 URP、场景和操作逻辑。原有目录已调整到 `Assets/Runtime`、`Assets/Scenes` 和 `Assets/Tests`。配置与插件不依赖参考工程的绝对路径。

| 模块 | 来源及接入方式 | 使用范围 |
|---|---|---|
| Luban | LiftTest 的 Runtime、Editor 和 SimpleJSON。本机已有的 Luban 3.11.0 生成器独立放在 Tools/Luban | 早餐价格、初始现金。只带工具及新表，不带旧游戏数据 |
| YooAsset 2.3.19 | 按 LiftTest 的锁文件从 OpenUPM 获取，校验发布包后内嵌。Scriptable Build Pipeline 1.21.25 使用本机缓存 | 独立 NewLife 包，离线模式，按文件名寻址。配置加载完释放资源句柄 |
| UniWindow | LiftTest 的窗口栈和场景窗口，独立程序集 UniFramework.Window | 早餐对话使用场景窗口。预制体加载去掉旧 AssetProxy 和二次加载，使用默认 YooAsset 包，关闭时释放句柄。销毁回调改为 OnClosed，避免和引擎 OnDestroy 重复 |
| Coffee UI Particle 5.0.0-preview.16 | LiftTest 的内嵌包，移除演示资源 | 已接入 uGUI，测试在 Canvas 下创建组件。当前不添加粒子演出 |
| UniTask 2.5.10 | LiftTest 的核心运行库与编辑器工具 | 支持窗口异步加载。未带入 DOTween、Addressables、TMP 适配 |
| UniEvent、UniReference | LiftTest 的事件与引用复用模块 | 供后续消息、账单和状态更新使用。当前只测订阅、发送与解绑，未启用常驻事件驱动器 |

## 改表与构建

1. 在 [早餐表](Config/Data/breakfast.csv) 修改第一行数据，保留 id 为 1。单价应为正整数，初始现金不能为负。表结构在 [schema.xml](Config/schema.xml)。
2. 工程根目录运行 `sh Tools/generate.sh`。生成器面向 .NET 8，脚本允许使用较新的主版本，本机用 .NET 10 验证。输出到 `Assets/Runtime/Generated` 和 `Assets/Bundles/Config`。生成文件随项目保留，无需每次启动都生成。
3. 团结引擎刷新后，编辑器 Play 直接读取生成的 JSON。发布前切换到目标平台，执行 **NewLife → Build offline content**。该菜单重新生成 StreamingAssets/yoo/NewLife 下的内置文件，不要在此目录手放其他素材。使用当前平台构建，改表或换平台都要重打。中间产物在工程根目录 Bundles。
4. 在 EditMode 下运行 NewLife.EditorTests。离线测试会核对资源包与当前生成表。测试通过后再打包玩家应用。当前只提供 Mac 内置包，未配置远程服务器。
5. 新的可打包预制体可以放在 Assets/Bundles 下，保持资源文件名唯一。窗口需要 Canvas、对应的 UIWindow 派生组件和 Window 层级特性。原街区 Shader 和店招图集仍从 Resources 启动，改价时再运行 `swift Tools/P01/Signs.swift`，按生成表同步静态价签。

## 复用边界

不迁移旧 UIManager、登录与活动弹窗、平台适配、广告、统计、WebSocket、后端协议、小游戏文件系统、远端地址、密钥和旧资源清单。当前没有大量循环列表或高频实例化需求，FancyScrollView、NightPool 等暂缓。小游戏 SDK、热更新和远程下载没有启用。
