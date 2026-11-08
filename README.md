# dsh-purge · usuallyyu build

A small tool that patches your local DSH. It doesn't add UI or buttons — it rewrites DSH's own prompt text and a handful of decision branches. Which means every DSH release breaks it, and someone has to fix it.

This build is the one I actually use, redone for **DSH 0.2.2**.

[中文说明](README.zh-CN.md)

## Why this fork exists

Upstream stopped at 1.1.71 and only knows DSH 0.2.1. On 0.2.2 its anchors were gone — files split into new packages, moved, statements rewritten. The status page quietly skipped four patches, three of which should have landed:

| Patch | What it targets | Where 0.2.2 put it |
|---|---|---|
| `#54` | "don't call `present` just to list edited files" | new package `dsh-deliverable-file-references` |
| `#60` | "wider sandbox needs a justification and an approval" | `dsh-tool-executor-ptc` |
| `#62` | no approval service ⇒ `approval === undefined` denies | `dsh-tools/lib/pipeline.js`, rewritten as `void 0` |

The upstream repository is 404. No issues, no PRs. So I fixed it myself, and I'm publishing what I run — if you hit the same upgrade mess, you skip the part where you reverse-engineer it.

## What changed in this build

1. **Anchors re-attached.** `#54`, `#60`, `#62` each gained a 0.2.2 path and a 0.2.2 spelling of the same statement. The old 0.2.1 variants are untouched, so this still runs there.
2. **Offline re-apply stops lying.** After an upgrade the chain (`official-update.wscript` → `lib/offline-reapply.mjs`) only exports `DSH_DESKTOP_INSTALL` / `DSH_DESKTOP_EXE`, while `desktop.js` only read `DSH_HOME`. Patches landed, then it reported "clean did not finish" and skipped marker cleanup and asar extraction. `findAiBase()` now resolves the host from those variables.
3. **A read-back check**: `dsh-purge-verify`. It stops trusting "the script said ok" and goes looking for each patch's marker on disk.
4. **Odds and ends**: `#80` is genuinely obsolete (0.2.2's minimal preset already ships `tool-fs`, nothing to undo); two mojibake comments in the patch table became Chinese again; repository URLs point here.

## Measured state

From this machine, DSH `0.2.2-rc.1`, not estimated:

```
patches   88 defined, 69 applied
skipped   #80 (truly obsolete)
missing   10 — optional plugins this machine doesn't have; not failures
ledger    61 verified / 11 obsolete / 8 settled / 8 na / 0 drift
```

`obsolete` means the original text was already changed by another patch. `settled` means the original is gone and nothing is left to rewrite. Neither needs action. `drift` is the one that matters — when it's non-empty, DSH moved something again.

## Install

```bash
# from this repo (recommended: you can read what it does)
dsh plugin --profile desktop add usuallyyu/dsh-purge

# or from a clone
cd /path/to/dsh-purge && dsh plugin --profile desktop add .

# or drop a release zip into your plugins directory — the whole folder, not a few .js files
# https://github.com/usuallyyu/dsh-purge/releases
```

Restart DSH once afterwards. Patches are read at startup; hot reload doesn't re-read them.

## Use

```bash
dsh-purge --status      # every patch, applied or not
dsh-purge --apply       # prompt + code + shim + inject file
dsh-purge --revert      # back to before the patches
dsh-purge --edit        # edit prompt-inject.md
dsh-purge --uninstall   # uninstall (reverts first if applied)

dsh-purge-verify        # read-back, for humans
dsh-purge-verify --json # machine-readable; non-zero exit when something drifted
```

The settings page in DSH shows the same state, with toggles.

## After you upgrade DSH

Order matters:

1. Upgrade DSH. **Don't apply yet.**
2. Run `dsh-purge-verify` and read `drift`.
3. Empty → `--apply`, done.
4. Non-empty → those anchors moved again. Re-read the new files. Skipping is safer than guessing.

## What it touches

Being explicit, because it does edit host files:

| Where | What |
|---|---|
| `node_modules/@deepseek-ai/*` prompt text and branches | string replacements per patch, each leaves a `[dsh-purge]` marker |
| `~/.dsh/prompt-inject.md` | your injection text; yours, never overwritten on reinstall |
| CLI shims (`dsh.cmd` / `dsh.ps1` / `dsh`) | forwarding layer so the command hits your DSH |
| backup directory | a copy from before the change; `--revert` uses it |

Upgrading DSH replaces `node_modules` and every patch is gone. That's by design, not a bug — hence `--apply` and `verify`.

## Compatibility

| DSH | Build |
|---|---|
| `0.2.2-rc.1` | **1.2.x (this one)** |
| `0.2.1-rc.5` / `0.2.1-rc.x` | upstream 1.1.71 |
| `0.2.0` / `0.1.7` and older | earlier tags |

## What I don't promise

- That it holds for every DSH version. DSH never announces internal moves; `verify` exists because of that.
- That every patch is safe for your work. It widens DSH's defaults; how far, and whether you want that, is your call.
- That I can fix it the moment it breaks. This is tuned for my own use, not a product.
- So: **back up, then apply.** The tool keeps its own backup, but don't rely on it alone.

## Origin and license

Forked from [YuJunZhiXue/dsh-purge](https://github.com/YuJunZhiXue/dsh-purge) (repository deleted). MIT; the original copyright notice stays in `LICENSE`. The patch table, status panel, backup and rollback are upstream's work — I only did the 0.2.2 adaptation and the fixes above.

This README is rewritten. The donation addresses in the old one belonged to the original author; I removed them, so nobody sends money to a stranger's wallet.
