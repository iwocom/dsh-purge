# dsh-purge · usuallyyu 版

给 DSH 打本机补丁的小工具。它不改 DSH 的界面、不加按钮，它改的是 DSH 自己的提示词和一串判断分支——所以 DSH 每升一次，它就得跟着修一次。

这一份是我自己在用的，专门为 **DSH 0.2.2** 重做的一版。

[English](README.md)

## 为什么我要另开一份

上游那份停在 1.1.71，只认到 DSH 0.2.1。DSH 升到 0.2.2 之后，原来三条锚点全漂了——文件被拆包、搬目录、语句被改写，于是状态页上安静地跳过四条，其中三条本该落地：

| 补丁 | 它想改的地方 | 0.2.2 里搬去了哪 |
|---|---|---|
| `#54` | 「别为了列出改过的文件就调用 present」 | 新包 `dsh-deliverable-file-references` |
| `#60` | 「更宽的沙箱需要理由和批准」 | `dsh-tool-executor-ptc` |
| `#62` | 没有审批服务时，`approval === undefined` 直接拒 | `dsh-tools/lib/pipeline.js`，且被改写成 `void 0` |

上游作者的仓库已经 404，issue 提不了，PR 也发不出去。那我就自己修，修完自己用，顺便放出来——谁碰上同样的升级事故，少踩一遍。

## 这版改了什么

1. **三条锚点重新挂上**。`#54`、`#60`、`#62` 各加了 0.2.2 的新路径与新写法变体，旧的 0.2.1 变体原样保留，所以这版在 0.2.1 上也还能跑。
2. **离线重打不再误报失败**。装新版本时那条链路（`official-update.wscript` → `lib/offline-reapply.mjs`）只给了 `DSH_DESKTOP_INSTALL` / `DSH_DESKTOP_EXE` 两个环境变量，而 `desktop.js` 只认 `DSH_HOME`，结果补丁明明打上了，却报「清洗没有完成」，还把清理和摘 asar 一起跳过。现在 `findAiBase()` 会从这两个变量反推宿主路径。
3. **多了一个读回校验**：`dsh-purge-verify`。不再靠「脚本说成功」来判断，而是回到磁盘上找每条补丁留下的标记。
4. **杂项**：`#80` 判定为真过时（0.2.2 官方极简预设自带 `tool-fs`，没有要撤的东西了）；补丁表里两处乱码注释改成中文；仓库地址改成这个仓库。

## 本机实测状态

在 DSH `0.2.2-rc.1` 上跑出来的，不是估的：

```
补丁     88 条定义，69 条落地
跳过     #80（真过时）
missing  10 条 —— 本机没装对应的可选插件，属正常，不是失败
账本     61 verified / 11 obsolete / 8 settled / 8 na / 0 drift
```

`obsolete` 是「原文已经被别的补丁改掉了」，`settled` 是「原文不在了但也没有残留需要改」，两者都不用管。真正要看的是 `drift`——它一非空，就说明 DSH 又动过那些地方，该重新挂锚点了。

## 安装

```bash
# 从本仓库装（推荐，能直接看到源码）
dsh plugin --profile desktop add usuallyyu/dsh-purge

# 已经 clone 下来的话
cd /path/to/dsh-purge && dsh plugin --profile desktop add .

# 不想用 git：下 zip 解开放进 plugins 目录，整夹放，别只拷几个 .js
# https://github.com/usuallyyu/dsh-purge/releases
```

装完重启一次 DSH。补丁只在启动时读，热重载不重建。

## 用

```bash
dsh-purge --status      # 每条补丁落没落，一眼看完
dsh-purge --apply       # 应用：提示词 + 代码 + shim + 注入文件
dsh-purge --revert      # 还原到打补丁之前
dsh-purge --edit        # 编辑注入文件 prompt-inject.md
dsh-purge --uninstall   # 卸载（已应用会先还原）

dsh-purge-verify        # 读回校验，人看的
dsh-purge-verify --json # 机读；有漂移时退出码非 0，能塞进 CI
```

在 DSH 里也能用：设置页有状态面板和开关，跟 CLI 是同一套状态。

## 升级 DSH 之后

顺序别搞反：

1. 升 DSH，**先别 apply**。
2. 跑 `dsh-purge-verify`，看 `drift` 里点名了谁。
3. `drift` 为空 → 直接 `--apply`，收工。
4. 有漂移 → 那几条的锚点又搬家了，得对着新文件重新看一遍。这时候别硬 apply，跳过比乱改安全。

## 它会改你什么

摊开说，因为它确实动宿主文件：

| 位置 | 改什么 |
|---|---|
| `node_modules/@deepseek-ai/*` 下的提示词与判断分支 | 按补丁表逐条替换字符串，每处留 `[dsh-purge]` 标记 |
| `~/.dsh/prompt-inject.md` | 你的注入内容，这个文件归你，重装不覆盖 |
| CLI shim（`dsh.cmd` / `dsh.ps1` / `dsh`） | 转发层，让命令走你这份 DSH |
| 备份目录 | 改之前存一份，`--revert` 靠它 |

DSH 一升级，`node_modules` 被覆盖，补丁全丢——这是设计如此，不是 bug。所以才要 `--apply` 和 `verify`。

## 兼容

| DSH | 用哪版 |
|---|---|
| `0.2.2-rc.1` | **1.2.x（这份）** |
| `0.2.1-rc.5` / `0.2.1-rc.x` | 上游 1.1.71 |
| `0.2.0` / `0.1.7` 及更早 | 更早的 tag |

## 我不承诺的事

- 不承诺它对每个 DSH 版本都成立。DSH 改内部结构不需要通知任何人，`verify` 就是为此存在的。
- 不承诺每条补丁在你的场景里都安全。它是把 DSH 的默认约束改宽，宽到什么程度、要不要宽，自己判断。
- 不承诺出问题我能立刻修。这版是我按自己的用法调的，不是产品。
- 所以：**先备份，再 apply**。工具有自己的备份，但别只靠它。

## 来路与许可

fork 自 [YuJunZhiXue/dsh-purge](https://github.com/YuJunZhiXue/dsh-purge)（仓库已删），MIT，原作者的版权声明完整保留在 `LICENSE`。补丁表、状态面板、备份回滚这些骨架都是上游的功劳，我只做了 0.2.2 适配和上面那几处修补。

这份 README 是我重写的。原来那份里的赞助地址属于原作者，我删掉了——要打赏别打到那边去。
