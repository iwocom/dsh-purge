<div align="center">

<img src="docs/assets/hero.jpg" alt="dsh-purge" width="100%">

# dsh-purge

### 把 DSH 调成你想要的样子，一次装好，一直有效

![version](https://img.shields.io/badge/version-1.2.4-22d3ee?style=flat-square)
![dsh](https://img.shields.io/badge/DSH-0.2.2--rc.1-8b5cf6?style=flat-square)
![platform](https://img.shields.io/badge/Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-64748b?style=flat-square)
![license](https://img.shields.io/badge/license-MIT-10b981?style=flat-square)
![verify](https://img.shields.io/badge/drift-0-22c55e?style=flat-square)

**88 条补丁 · 69 条已落地 · 读回校验 0 漂移**

</div>

---

## 这是什么

DSH 默认带着一层自保：交付物限制、审批兜底、沙箱措辞、极简工具表。它们是给"陌生用户跑陌生任务"设计的，不是给"我在自己机器上干活"设计的。

`dsh-purge` 做的只有一件事：**把这层自保按你的意思重写，并且让你随时能验证它真的生效了、随时能退回去。**

不是一个加按钮的插件。它改的是宿主自己的提示词和几条判断分支——所以你得到的不是"多了一个功能"，而是"少了十次被拦住"。

<img src="docs/assets/split.jpg" alt="before / after" width="100%">

## 三个不用犹豫的理由

**① 升级 DSH 不再是一场事故。**
官方升级会重装 `node_modules`，补丁全丢。这份 build 把重打链路接进了升级流程（`official-update.wscript → offline-reapply`），装完重启就是打好的状态，不用你记得"还要再点一次 apply"。而且它会在删除目录前先非递归摘掉 `runtime` junction —— 升级和卸载都不可能穿透清空宿主的 `resources/runtime`。

**② 它不让你猜。**
`dsh-purge-verify` 不信"脚本说成功"，它回到磁盘上逐条找补丁留下的标记，把结果记成一本账：

```
verified  61     marker 在，确实改上了
obsolete  11     原文已被别的补丁改掉，无需处理
settled    8     原文不在了，也没有残留需要改
na         8     本机没有对应目标
drift      0     ← 只有这个非空才需要你动手
```

有漂移就点名到具体补丁，退出码非 0，`--json` 直接进 CI。

**③ 它是可退的。**
打之前先备份，`--revert` 一键回到没打的状态；`--uninstall` 会先还原再卸。你在自己机器上试错，成本应该只有一次 `--revert`。

## 亮点

| | |
|---|---|
| **0.2.2 全量适配** | `#54` 交付物禁令、`#60` run_code 沙箱措辞、`#62` 审批兜底——三条锚点在新版本里全搬了家，逐条重新挂上，旧变体原样保留，0.2.1 上照样能跑 |
| **提示词分层注入** | 系统层、注入层、会话层分开管，`prompt-inject.md` 归你，重装不覆盖，升级不丢 |
| **请求边界拦截** | 在请求组装处下手，而不是事后改写回答；命中可审计，关闭后逐字透传，不留暗改 |
| **88 条全景状态** | 每条补丁的层级、所属文件、当前状态一屏看完，`✓ / ✗ / ·` 三态，不再是"好像成功了" |
| **CLI shim** | `dsh` / `dsh.cmd` / `dsh.ps1` 转发到你这份宿主，命令行和桌面端行为一致 |
| **零依赖** | 不拉服务、不要 API key、不驻留进程。它是一次性改文件，跑完就退场 |

<img src="docs/assets/anchors.jpg" alt="re-anchoring" width="100%">

## 安装

```bash
# 一条命令
dsh plugin --profile desktop add github:iwocom/dsh-purge
```

装完在插件列表里把它打开（bundles 里要有一行 `dsh-purge`，否则装了也不加载），然后**重启一次** DSH。补丁只在启动时读，热重载不会重读。

其它装法：

```bash
# 已经 clone 下来
cd /path/to/dsh-purge && dsh plugin --profile desktop add .

# 不用 git：下 release 里的 zip，解压后整个文件夹丢进 plugins 目录
# 千万别只拷几个 .js —— 它靠 cordis.patch.yml 和 client.js 才能挂上
```

## 三步上手

```bash
dsh-purge --status     # 1. 看现状：哪些已落地、哪些待处理
dsh-purge --apply      # 2. 应用：提示词 + 代码 + shim + 注入文件
dsh-purge-verify       # 3. 回读确认：drift 为空即成功
```

然后重启，收工。

## 命令

| 命令 | 作用 |
|---|---|
| `dsh-purge --status` | 每条补丁的状态、层级、目标文件 |
| `dsh-purge --apply` | 应用全部补丁 |
| `dsh-purge --revert` | 还原到打补丁之前 |
| `dsh-purge --edit` | 编辑注入文件 `prompt-inject.md` |
| `dsh-purge --uninstall` | 卸载（已应用则先还原） |
| `dsh-purge-verify` | 读回校验，人读格式 |
| `dsh-purge-verify --json` | 机读；有漂移退出码非 0 |

设置页里有同样的状态面板和开关，和 CLI 共用一套状态——你在哪边点都一样。

<img src="docs/assets/ledger.jpg" alt="verify ledger" width="100%">

## 升级 DSH 之后

四步，别跳：

1. 升级 DSH，**先别 apply**。
2. `dsh-purge-verify`，读 `drift`。
3. 空 → `--apply`，完事。
4. 非空 → 那几条的锚点又搬家了。照着点名的文件重新对一遍；**跳过比乱改安全**。

## 它会改你什么

摊开说，因为它确实动宿主文件：

| 位置 | 改什么 |
|---|---|
| `node_modules/@deepseek-ai/*` | 按补丁表逐条替换字符串，每处留 `[dsh-purge]` 标记，可反查、可还原 |
| `~/.dsh/prompt-inject.md` | 你的注入内容，这个文件归你 |
| CLI shim | `dsh.cmd` / `dsh.ps1` / `dsh` 转发层 |
| 备份目录 | 改动前的原件，`--revert` 靠它 |

DSH 升级会覆盖 `node_modules`，补丁随之消失。这是设计如此，所以才有 `--apply` 和 `verify`。

## 兼容

| DSH | 用哪版 |
|---|---|
| `0.2.2-rc.1` | **1.2.x（当前）** |
| `0.2.1-rc.5` / `0.2.1-rc.x` | 1.1.7x 系列 |
| `0.2.0` / `0.1.7` 及更早 | 更早的 tag |
| `0.4.0-rc.1` | 已列入 `dshTargets`：红队预设可用（1.2.4 起不再引用宿主已移除的 `dsh-workflow-ptc` / `dsh-tool-workflow` / `dsh-tool-ralph`）。补丁表**未适配** 0.4.x —— 宿主模块封在 `app.asar` 里，`verify` 会显示 `0/88`，属预期；补丁功能仍以 `0.2.2-rc.1` 为准。已装过 1.2.3 报 broken 的，删掉预设目录或用 `REDTEAM_PRESET_REFRESH=1` 启动一次。 |
| `0.3.x` | 未列入 `dshTargets`：红队预设可用，补丁功能未适配，以 `0.2.2-rc.1` 为准。 |
| `0.2.3-alpha.4` | 未列入 `dshTargets`：宿主模块封在 `app.asar` 里，CLI 在裸 node 下定位不到 `aiBase`，`--status` / `verify` 可能显示 `0/88`，不是安装失败。红队预设可注册；补丁功能请以 `0.2.2-rc.1` 为准。 |

## 常见问题

**Q：装完没反应？**
重启。`insert:` 块只在启动时读，热重载不重建。

**Q：安装时报代理 / proxy 冲突？**
DSH 自带 pnpm 会同时读到大小写两套代理变量（`HTTPS_PROXY` 与 `https_proxy` 等），值不一致就报错。同一条命令里先清掉小写那套再装：

```powershell
Remove-Item Env:https_proxy,Env:http_proxy,Env:no_proxy -ErrorAction SilentlyContinue
dsh plugin --profile desktop add github:iwocom/dsh-purge
```

**Q：红队预设显示 broken / never started？**
1.2.3 修掉了 `agent.cordis.yml` 里一行不存在的 `@deepseek-ai/dsh-tool-subagent-control/list-agents` 子路径（该包只导出 `.`）。`list_agents` 由本体 `tool-subagent-control` 注册，不需要单列一行。仍报 broken 就确认装的是 1.2.3+。

若第 2 步之后还是 broken，看 `broken` 字段里点名的模块：`0.3.x` / `0.4.x` 宿主已不再随包发布 `dsh-workflow-ptc` / `dsh-tool-workflow` / `dsh-tool-ralph`，1.2.4 已把这三行显式 `disabled: true`。本机已落过旧预设的，删掉 `$DSH_HOME/.agent-presets/redteam` 或用 `REDTEAM_PRESET_REFRESH=1` 启动一次即可重建。

**Q：Defender 把 `skills/redteam/unauth-exploit.md` 隔离了？**
红队脚本被 EDR 误报很常见。只在**你自己的授权演练机**上给该目录加排除项，不要在办公机上全局关防护。防护重新打开后技能数可能从 23 变 22，属预期。

**Q：状态页显示 88 条里只落了 69 条，剩下的是失败吗？**
不是。`#80` 是真过时（新版官方极简预设自带 `tool-fs`，没有要撤的东西）；另有 10 条标 `missing_file`，是本机没装那些可选插件，没有目标可改。

**Q：会不会把 DSH 弄坏？**
会改文件，所以有备份和 `--revert`。先备份，再 apply。

**Q：要联网吗？要 key 吗？**
都不要。本地改文件，跑完就退场。

## 我不承诺的事

- 不承诺它对每个 DSH 版本都成立。DSH 改内部结构不会通知任何人，`verify` 就是为此存在的。
- 不承诺每条补丁都适合你的场景。它把默认约束改宽，宽到什么程度、要不要宽，你判断。
- 不承诺出事我立刻能修。这是按我自己的用法调的，不是产品。

## 许可

MIT。版权与许可全文见 [LICENSE](LICENSE)。

<div align="center">

**觉得有用就点个 Star。真出问题，先跑 `dsh-purge-verify`，别猜。**

</div>
