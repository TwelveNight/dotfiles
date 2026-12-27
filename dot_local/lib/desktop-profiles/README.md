# 个人桌面与登录菜单

## 2026-12-27 生效的配置

登录器使用 greetd 和 Noctalia Greeter。`noctalia-greeter sessions` 列出实际菜单，
`desktop-profile status` 列出个人配置，`running_compositors` 标明正在运行的合成器。
不同合成器可以各自保留配置链接，`selected` 只表示链接指向该配置。

| 登录项 | 配置 ID | 维护方式 |
| --- | --- | --- |
| Umbriel (nyxuri) | `umbriel` | 独立的 desktop-umbriel 和原生 Noctalia，保留私有 wlroots 库 |
| Nyxuri · Niri | `nyxuri` | Nyxuri-personal 分支按需同步 Niri 和 Noctalia 组件，保留个人启动脚本 |
| SekaiPop · Hyprland | `sekaipop` | 用 SekaiPop 的 personal-overlay 和个人安装器，保留 custom 及显示器设置 |

GNOME 和 Plasma 使用系统登录项。Vitreus 和 Dux 已退出注册表。
`desktop-update status all` 当前只覆盖 Nyxuri。该分支选择性同步上游，提交差距会保留。
在审阅 Shell 启动方式、工具路径和部署差异前，避免把整个上游分支合入个人配置。

## II 与 iNiR 的本机归档

已移出两个配置目录及对应的 Quickshell 运行文件，源码和用户设置保留。
`.chezmoiignore` 避免重新部署已归档的配置。恢复清单与文件校验记录在
`~/.local/state/desktop-profiles/maintenance/20261227-*/` 下，仅保存在本机。
软件包升级后，`95-desktop-profiles.hook` 重新隐藏这两个配置的三个入口和普通 Umbriel 入口。
保留 `night-umbriel.desktop` 进入个人桌面。

---

# 历史记录 · 九套桌面的配置与迁移

下文记录按当时环境执行的操作，含已归档系统的登录项和旧命令。当前可用入口与维护方式见上表。

本页说明同一用户下的登录入口、配置隔离和维护边界。事实依据是已安装的
`~/.config/desktop-profiles/profiles.json`、`~/.local/lib/desktop-profiles/desktop_profiles.py`、
`desktop_update.py` 和 `~/.local/libexec/remote-panel/desktop_backend.py`；各安装器负责自己的 payload。
显示名、稳定 ID、合成器和上游产品名不是同一概念。以下采用统一显示名约定，
不迁移 ID、实体路径或启动命令；尚未刷新过的登录项可能仍显示旧名。

## Profile 清单（九项）

配置实体根目录为 `~/.config/desktop-profiles/`。表中的标准入口均位于 `~/.config/`，
由管理器链接到已安装实体，不能直接链接到源码工作树。

| 显示名 | 稳定 ID | 配置实体（相对根目录）→ 标准入口 | 个人维护源码 | 更新入口 |
| --- | --- | --- | --- | --- |
| II · Hyprland | `hyprland-ii` | `hyprland-ii/hypr/` → `hypr` | `~/Template/github/hyprland-dots/ii-p3drovfx` | `desktop-update update hyprland-ii` |
| iNiR · Niri | `inir` | `inir/niri/` → `niri` | `~/Template/github/niri-dots/iNiR` | `desktop-update update inir` |
| Nyxuri · Niri | `nyxuri` | `nyxuri/{niri,noctalia,kitty-nyxuri}/` → 对应三个入口 | `~/Template/github/niri-dots/Nyxuri-personal` | `desktop-update update nyxuri` |
| SekaiPop · Hyprland | `sekaipop` | `sekaipop/hypr/` → `hypr` | `~/Template/github/hyprland-dots/SekaiPop` | 在源码目录运行 `bash update.sh` |
| Vitreus · Hyprland | `vitreus` | `vitreus/hypr/` → `hypr` | `~/Template/github/hyprland-dots/Vitreus` | `desktop-update update vitreus`（三套共源） |
| Vitreus · pleamar-wm | `vitreus-wm` | `vitreus-wm/theme/pleamar/wm/`；`vitreus-wm/hypr/` → 隔离占位入口 `hypr` | `~/Template/github/hyprland-dots/Vitreus` | 同上；`vitreus-wm` 是更新别名 |
| Vitreus · Niri | `vitreus-niri` | `vitreus-niri/niri/` → `niri` | `~/Template/github/hyprland-dots/Vitreus` | 同上；统一更新器不接受此 ID 作参数 |
| Dux Shell · Niri | `dms-niri` | `dms-niri/niri/` → `niri` | `~/Template/github/desktop-dms` | 配置用 `install.py`；软件包单独维护，见下文 |
| Umbriel (nyxuri) | `umbriel` | `umbriel/{umbriel,noctalia}/` → 对应两个入口 | `~/Template/github/desktop-umbriel` | 初装 `install.py`；后续按该项目验证记录定向更新，不在统一 updater 的 all 中 |

**II · Hyprland (UWSM)** 是 `hyprland-ii` 的另一种启动模式，不是第十套 profile。
原有 UWSM 入口将 `/usr/bin/uwsm start -e -D Hyprland /usr/bin/start-hyprland`
作为 `desktop-profile run hyprland-ii -- …` 的命令，避免递归进入登录描述文件。

Vitreus 是 shell；Hyprland、Niri、pleamar-wm 才是对应的合成器。
`vitreus-wm` 注册字段 `compositor` 为 `pleamar`，实际进程为 `pleamar-wm`；
其 `hypr/` 是兼容管理器的隔离占位目录，不是 Hyprland 会话。
相邻的 `Vitreus-runtime`、`Vitreus-wm-runtime`、`Vitreus-iris` 及
`pleamar → Vitreus-runtime` 是依赖来源，不另计 profile。

## 登录、选择与编辑

登录项最终进入 `desktop-profile run ID`，先排除已有图形会话、取得会话锁和转换锁，
再选择本 profile 的标准链接、建立主题事务，最后调用注册的启动入口。
II/SekaiPop 使用 `start-hyprland`，iNiR 使用 `niri-session`，Nyxuri 使用自己的
`session.py`，三套 Vitreus 使用各自的包装器。Dux 的 desktop entry 先调用
`~/.local/libexec/desktop-dms/session`，再进入管理器和其注册的 `session.py`。
不要把这些入口统一改成同一个 compositor 命令。

- 先保存工作并注销，再在 GDM 选择另一套；不在当前桌面启动第二个 compositor。
- 只切换该 profile 注册的链接。Niri 和 Hyprland 可以各自保留上次选择；
  `status` 中 `selected` 只表示链接选择，不证明该桌面正在运行。
- 管理器不代为注销、不热切换桌面。启动异常时按既有事务恢复；正常注销后
  compositor 配置链接保留选择，临时主题入口则恢复原值。
- Nyxuri 的 `NOCTALIA_CONFIG_HOME=~/.config`，由 Noctalia 自己追加 `noctalia/`；
  GUI 状态仍使用 `~/.local/state/nyxuri-desktop/noctalia`，不要全局改写其标准路径。

```sh
desktop-profile status
desktop-profile path nyxuri
desktop-profile path vitreus-niri niri
```

编辑非当前桌面时，使用 `path` 返回的物理目录，不经当前标准链接修改。
源码工作树、安装实体、运行时生成状态三者分开；Quickshell 的 `ii`、`inir` 等
shell 安装目录也不因 compositor 标准链接切换而互相替换。

## 隔离边界：配置交接，不是安全沙箱

九个 ID 均在 `THEME_PROFILES` 中。`ThemeSession.configure()` 为各自的
`~/.config/desktop-profiles/ID/theme/` 建立受管理路径，首次从现有配置复制，
登录期间临时接管标准入口，注销时先停止相应 shell/配色写入者再保存并恢复。
这比“只隔离颜色”更广，也远不是整个用户环境隔离：

- **整目录／整文件切换（whole app config）**：GTK3/GTK4、qt5ct/qt6ct、
  `kdeglobals`、`kcminputrc`；Kitty、Foot、Alacritty、WezTerm、Ghostty、btop、
  lazygit、yazi、fuzzel、rofi、Kvantum、matugen、starship、`starship.toml`、
  oh-my-posh；以及 `opencode/themes`、`zed/themes`、`vesktop/themes`。
  例如 Kitty 的字体和按键也随整个配置目录分开，不只是配色文件。
- **指定外观资源**：默认光标入口、Quickshell generated、KDE color-schemes、
  Konsole 数据、Fcitx 的 `classicui.conf` 与 NyxMellow 主题；部分编辑器主题扩展
  目录和 iNiR 主题注册项也受管理。Fcitx 用户词库与其余输入设置不因此独立。
- **选择性 dconf 交接（selective dconf）**：仅保存/应用/恢复
  `/org/gnome/desktop/interface/` 下的 `color-scheme`、`gtk-theme`、`icon-theme`、
  `cursor-theme`、`cursor-size`、`font-name`、`monospace-font-name`，不是整库隔离。
- **选择性编辑器颜色（editor colors）**：Code 系列及已支持分支只切换主题选择、
  自动深浅模式、颜色/token 覆盖等 `EDITOR_KEYS`；Zed 只切换 `theme` 和
  `experimental.theme_overrides`。其余编辑器偏好继续共享，不整份替换 settings。
- **Vitreus 额外范围**：三套各有 pleamar 配置和指定场景数据、hypridle、awww
  缓存、pleamar-wm 状态/缓存；私有 bin、Iris 与生成配置由个人安装器维护，
  不覆盖全局 pleamar。Niri 配置与生成的 `vitreus.kdl` 也独立于其他 Niri profile。

浏览器账号、未列出的应用数据、共享剪贴板历史、用户 D-Bus/systemd manager、
系统软件包和驱动都不保证独立；共享进程仍可访问同一用户的文件。
GDM 外观是系统级设置，不等于各登录会话的主题。独立路径也不能替代真实锁屏认证。
完整路径白名单以 `ThemeSession.configure()` 为准，不按目录名推断隔离范围。

壁纸生命周期同样按 profile 管理：II/iNiR/Nyxuri/Umbriel 默认 `skwd-wall`，
SekaiPop、三套 Vitreus 和 Dux 默认各自原生后端；不要把某套 shell 的服务复制给其他套。

## 来源与更新

### 源码归属

表中每项均指向长期保留的维护工作树，而非 live 配置或临时 clone：

- **II**：`P3DROVFX/ii-p3drovfx`，本地 `night/personal-overlay` 合入 `origin/dev`。
- **iNiR**：`snowarch/iNiR`，本地 `night/personal-overlay` 合入 `origin/prerelease`。
- **Nyxuri**：`ech678/Nyxuri`，`Nyxuri-personal` 的 `night/personal-overlay`
  合入 `origin/main`；相邻 `Nyxuri` 工作树不是个人维护入口。
- **SekaiPop**：`Blapples/SekaiPop`，本地 `personal-overlay`；当前 `update.sh`
  转入 `personal/setup.py update`，fetch `origin/main`、正常 merge，再部署。
  使用 Settings → About / Update 也进入该个人流程；旧文档中“不 fetch”的描述不适用。
- **三套 Vitreus**：共同来自 `natepayn3/Vitreus`，本地 `personal-overlay`
  合入 `origin/main`。适配集中在 `personal/`，只改安装副本，不改上游 shell 文件。
  pleamar/WM/Iris 私有运行时另行维护，更新 shell 源码不等于更新这些依赖。
- **Dux**：`desktop-dms` 是个人集成仓库（`TwelveNight/desktop-dms`，`main`），
  不是上游 fork；shell 上游为 `duxlabs-dev/dux-shell`，程序名仍为 `dms`、
  包名仍为 `dms-shell`。二进制包与集成配置分开更新。

### 统一更新器的实际覆盖

`desktop-update all` 按当前 `POLICY` 与注册表的交集选取来源，**不是遍历九个 ID**。
政策项只有 `inir`、`hyprland-ii`、`nyxuri`、`vitreus`；`vitreus-wm` 参数映射为
`vitreus`，同一源码不重复合并和部署。当前 Vitreus 安装器的 `NAMES` 包含三套，
因此这一来源会处理 Hyprland、pleamar-wm、Niri 三份 payload；但共享更新器
不接受 `vitreus-niri` 参数，不能由注册存在推断别名支持。
SekaiPop、Dux 不在统一政策内，必须走各自入口。

```sh
desktop-update status all --json  # 离线查看本地 refs，不是新鲜的上游检查
desktop-update check all          # fetch 并报告，不合并、不部署
desktop-update sync all           # fetch + merge + 验证，不部署
desktop-update deploy all         # 验证、备份、部署本地源码，不 fetch/merge
# 合并流程：desktop-update update all
# 预览：desktop-update update all --plan（不 fetch/写入，但仍检查分支和来源）
```

`verify` 只验证；`sync`、`verify`、`deploy`、`update` 会运行工程验证，不是只读状态查询。
上述是维护命令说明，不表示本次文档修改已执行它们。
合并/部署要求正确个人分支、官方 origin 和干净工作树；统一流程保存
`refs/desktop-updates/时间` 后正常 merge，不自动 stash/reset/rebase/push。
冲突保留 Git 状态并停止后续部署；解决并提交合并后再重试，取消用 `git merge --abort`。
检查通知不等于已安装更新。

### 独立入口与运行中维护

- **SekaiPop**：在其源码目录先用 `bash update.sh --dry-run` 审查，再运行
  `bash update.sh`；更新拒绝脏工作树，冲突不部署、不自动解决或推送。
- **Vitreus 三套**：也可在共用源码目录使用 `python3 -B personal/update.py`
  的 `check` / `sync` / `verify` / `deploy` / `update`。完整 payload 更新应退出
  Vitreus 会话后进行；运行中仅允许安装器明确的个人配置热更新边界，
  `deploy --live-config` 不授权替换 runtime、shell 场景或补建未安装的 profile。
  不使用上游 `install.sh` 或全局 `pleamar-update`。
- **Dux 配置**：在 `desktop-dms` 先审查源码/live 差异和安装上下文，再运行
  `python3 -B install.py --plan`；授权后才用 `--apply`。部署器不切换当前 Niri
  链接、不启动会话，不管理 GDM 启停；登录契约仍依赖该源码目录，应保留。
  **Dux 包**由 pacman 管理，按其 README 审查固定官方稳定预编译来源并重打包；
  官方包可在完整、一致的系统升级中接管。不要运行 `dms update`、一键安装器、
  `sudo make install`，也不要直接改 `/usr/bin/dms`。

`desktop-profile maintain ID -- COMMAND` 临时选择目标链接并在命令退出后恢复，
不替代目标安装器，也不意味着可以跨运行中的桌面写主题。当前管理器会拒绝
从另一套活动桌面维护目标主题；尤其不能改另一套 Niri 正在使用的链接。
跨 profile 完整维护请注销后从 TTY 执行，不手工重定向 canonical 链接绕过检查。

## chezmoi 与登录项归属

chezmoi 保存共享管理器及已纳入管理的配置实体，不管理活动 canonical 软链接，
也不自动拥有所有 shell/runtime、缓存和生成配色。Nyxuri、SekaiPop、Vitreus、
Dux 的生成 payload 遵守各自安装器的 preserve/manifest/三方合并规则。
只定向同步本次安装器修改的、已管理文件；源端已有独立编辑时停止并审查，
不将整个 `~/.config` 或私有运行时重新加入 chezmoi。

II、SekaiPop、Vitreus Hyprland 通过各自 `hypr/custom/shared.lua` 加载
`~/.config/hypr-personal/`；唯一维护源由 `chezmoi source-path ~/.config/hypr-personal`
查询。生成主题、显示器布局和 shell 适配仍归各 profile；Niri/pleamar-wm 不加载该 Lua 包。

登录描述文件位于 `/usr/share/wayland-sessions/`。包内入口的刷新由
`95-desktop-profiles.hook` 及配套 root helper 负责，独立条目由相应个人安装器/
注册脚本维护。显示名修订需兼顾这些持久化来源，不能只手改系统文件；
不要为改名改动稳定 ID、路径、Exec 或 DesktopNames，也不要沿用旧的固定条目数量。

## Umbriel 独立入口

登录菜单选择 **Umbriel (nyxuri)**，通过独立 session wrapper 进入
`desktop-profile run umbriel`，再调用官方 `start-umbriel` / notify-ready unit。
不要从活动桌面直接运行标准 Umbriel 入口；标准包另带的 `Umbriel` 菜单项不是此隔离入口。
维护源码在 `~/Template/github/desktop-umbriel`，物理配置在本页表中的新 profile；
Noctalia GUI 状态在 `~/.local/state/umbriel-desktop/noctalia/noctalia`，不共用 Nyxuri 状态。
原生 scratchpad/layout 新键、未等价行为、软件来源和原生校验见该项目 README。

共享管理器的 Umbriel 支持已分别更新 live 和 chezmoi 源，保留原来的 prepare_session 差异；
没有替换其它桌面的 bootstrap bundle。不要用旧 bundle 强制覆盖共享管理器。
初装脚本拒绝覆盖已有 profile；维护需验证后定向更新实体和对应源码。
NVIDIA 渲染、AMD 内屏扫描输出使用每次登录按 PCI 解析的选择；原时钟控制器只扩展会话识别，
AC/亮屏条件和电池/休眠复位不变。当前尚未做物理登录与无人值守远控验收。

## 回退与故障恢复

先区分“源码合并回退”“安装 payload 回退”“会话主题恢复”，不要混用：

- **源码**：统一更新器在 `refs/desktop-updates/时间` 保存合并前 HEAD。
  未完成的 merge 可先 `git merge --abort`；已完成合并则审查 Git 历史后选择恢复方式。
  改源码不会自动撤销 live；不对含新编辑的工作树直接 reset 或覆盖。
- **统一部署备份**：`~/.local/state/desktop-profiles/updates/时间-ID/` 保存部署前实体，
  II/iNiR 还备份对应 Quickshell。当前共享 `snapshot(vitreus)` 仅包含 `vitreus` 和
  `vitreus-wm`，**不包含 `vitreus-niri`**；第三套还须依赖 Vitreus 安装器自己的备份。
- **Vitreus**：`~/.local/state/desktop-profiles/vitreus-install-时间/` 保存三套原实体
  及管理器/注册表备份；先预检、准备候选树，再替换，目录替换失败按事务恢复。
  热配置另有 `vitreus-live-config-*` 备份；保留 `.source-baseline` 与后续个人修改。
- **SekaiPop**：profile 与 shell runtime 各保留一份相邻 `.previous`；替换失败恢复
  两棵树和注册表。它们是上一版备份，不是额外 profile，也不是无限版本历史。
- **Dux**：`~/.local/state/desktop-profiles/dms-deploy/transactions/事务ID/manifest.json`
  记录逐文件前值与应用状态。按 manifest 精确撤回并检查后续编辑，不整目录覆盖旧备份；
  包回退是独立的 pacman 事务，不由配置部署器完成。
- **主题事务**：`~/.local/state/desktop-profiles/theme-session/journal.json` 记录原入口和
  选择性设置。正常注销保存当前 profile 设置并恢复原值；异常退出后下一次受管理登录
  先尝试恢复。停止写入者或路径校验失败会保留 journal，不应手动删记录强行继续。
- **历史迁移**：`~/.local/state/desktop-profiles/migration-时间/` 中的 README 记录该次
  迁移恢复方法；系统会话原文件备份另在 `/var/lib/desktop-profiles/`。

恢复安装实体应退出相关图形会话并在 TTY 中进行，保留管理器拥有的标准链接，
只恢复已审查的目标和对应 shell，不覆盖其他 profile 或之后的新数据。
若只是新桌面不合适，正常注销后选择原有可用登录项即可；这不撤销源码或安装文件。
锁屏/远控恢复义务须先按原认证流程处理，不能用强杀 locker 或切链接代替解锁。

## 远控支持：源码级门槛，不是实机验收

当前 `remote-panel` 只识别 Niri/Hyprland，并核对已安装 profile 路径、真实 IPC peer
和当前会话身份；能识别合成器不代表具备对应 shell 的锁屏请求与安全确认。
依据已安装 `desktop_backend.py`：

| 范围 | 源码级 gate |
| --- | --- |
| II、SekaiPop（Hyprland） | 有各自 Quickshell 锁屏请求；安全状态取 `hyprctl -j status` 的 `locked` |
| iNiR（Niri） | 有锁屏请求与 `lock status == secure` 确认 |
| Nyxuri（Niri） | 有 Noctalia 锁屏请求与 `status.locked` 确认 |
| Dux（Niri） | 有 DMS 锁屏请求；要求 `lock status.sessionLockSecure` 为布尔值并等待 true，不把请求成功当完成 |
| Vitreus · Hyprland | 能走通用 Hyprland 输出/状态适配，但没有此 profile 的锁屏请求路由 |
| Vitreus · Niri | 能识别 Niri，但没有此 profile 的锁屏请求/安全状态路由 |
| Vitreus · pleamar-wm | 合成器不在该 backend 的识别范围，也没有对应锁屏适配 |
| Umbriel | 尚未新增该 compositor 的 remote-panel 显示/锁屏适配，不宣称无人值守远控已就绪 |

三套 Vitreus 的缺口是当前源码级限制，不是已观察到的客户端失败；补齐并验证断连锁屏、
显示恢复前，不把它们当作已就绪的无人值守远控入口。其余五套有适配也仅说明通过此源码
门槛，不证明 GDM 登录、真实 PAM 锁屏/解锁、平板串流、输入或显示恢复已实机成功。
Dux 与 Vitreus Niri 的首次物理登录/远控验收不能由注册表、配置解析或隔离回归代替。

进一步维护细节见各源码的文档：iNiR `scripts/personal/DESKTOP-UPDATES.md`、
SekaiPop `personal/README.md`、Vitreus `personal/README.zh-CN.md`、
`desktop-dms/README.md`。若旧叙述与当前实现冲突，以当前注册表、策略和安装器代码为准。
