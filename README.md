<div align="center">

<img src="docs/assets/hero.jpg" alt="dsh-purge" width="100%">

# dsh-purge

### Turn DSH into your DSH. Installed once, effective from then on.

![version](https://img.shields.io/badge/version-1.2.4-22d3ee?style=flat-square)
![dsh](https://img.shields.io/badge/DSH-0.2.2--rc.1-8b5cf6?style=flat-square)
![platform](https://img.shields.io/badge/Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-64748b?style=flat-square)
![license](https://img.shields.io/badge/license-MIT-10b981?style=flat-square)
![verify](https://img.shields.io/badge/drift-0-22c55e?style=flat-square)

**88 patches · 69 applied · 0 drift on read-back**

</div>

---

## What it is

DSH ships with a layer of self-protection: deliverable restrictions, approval fallbacks, sandbox wording, a minimal toolset. Those defaults are built for "a stranger runs a stranger's task" — not for "I'm working on my own machine."

`dsh-purge` does exactly one thing: **rewrite that layer to your terms, and let you verify it actually happened — and roll it back whenever you want.**

Not a plugin that adds buttons. It edits the host's own prompt text and a handful of decision branches. What you get isn't "one more feature" — it's ten fewer interruptions.

<img src="docs/assets/split.jpg" alt="before / after" width="100%">

## Three reasons you won't hesitate

**① Upgrading DSH is no longer an incident.**
An official upgrade reinstalls `node_modules` and every patch vanishes. This build wires re-application into the upgrade path (`official-update.wscript → offline-reapply`), so after the restart you're already patched — no "oh right, apply again". It also detaches the `runtime` junction non-recursively before any delete, so neither upgrade nor uninstall can ever walk through and empty the host's `resources/runtime`.

**② It doesn't make you guess.**
`dsh-purge-verify` ignores "the script said ok". It goes back to disk, looks for the marker each patch leaves, and writes a ledger:

```
verified  61     marker present — the change is real
obsolete  11     original text already changed by another patch
settled    8     original gone, nothing left to rewrite
na         8     no such target on this machine
drift      0     ← only this one means you have work to do
```

Drift names the exact patch, exits non-zero, and `--json` drops straight into CI.

**③ It's reversible.**
Backup before touching anything; `--revert` returns to the unpatched state; `--uninstall` reverts first. Experimenting on your own machine should cost one `--revert`, not a reinstall.

## Highlights

| | |
|---|---|
| **Full 0.2.2 coverage** | `#54` deliverable wording, `#60` run_code sandbox phrasing, `#62` approval fallback — all three anchors moved in the new release; each is re-attached, old variants kept, so 0.2.1 still works |
| **Layered prompt injection** | system / injection / session handled separately; `prompt-inject.md` is yours, never overwritten on reinstall, never lost on upgrade |
| **Boundary-level interception** | operates where the request is assembled rather than rewriting the answer afterwards; hits are auditable, and with it off the stream passes through byte for byte |
| **88-patch panorama** | layer, target file and state for every patch on one screen, `✓ / ✗ / ·` — no more "looks like it worked" |
| **CLI shims** | `dsh` / `dsh.cmd` / `dsh.ps1` forward to this host, so shell and desktop behave the same |
| **Zero dependencies** | no service, no API key, no resident process. It edits files and exits |

<img src="docs/assets/anchors.jpg" alt="re-anchoring" width="100%">

## Install

```bash
dsh plugin --profile desktop add github:iwocom/dsh-purge
```

Enable it in the plugin list afterwards (a `dsh-purge` row must exist in `bundles`, or it installs without loading), then **restart DSH once**. Patches are read at startup; hot reload won't re-read them.

Other ways in:

```bash
# from a clone
cd /path/to/dsh-purge && dsh plugin --profile desktop add .

# no git: grab the zip from Releases, unpack, drop the whole folder into plugins
# don't copy a few .js files — it needs cordis.patch.yml and client.js to mount
```

## Three steps

```bash
dsh-purge --status     # 1. what's applied, what isn't
dsh-purge --apply      # 2. prompt + code + shim + inject file
dsh-purge-verify       # 3. read back: empty drift means done
```

Restart, done.

## Commands

| Command | What it does |
|---|---|
| `dsh-purge --status` | state, layer and target file for every patch |
| `dsh-purge --apply` | apply everything |
| `dsh-purge --revert` | restore the pre-patch state |
| `dsh-purge --edit` | edit `prompt-inject.md` |
| `dsh-purge --uninstall` | uninstall (reverts first if applied) |
| `dsh-purge-verify` | read-back check, human format |
| `dsh-purge-verify --json` | machine-readable; non-zero exit on drift |

The settings page shows the same panel and toggles, sharing one source of truth with the CLI.

<img src="docs/assets/ledger.jpg" alt="verify ledger" width="100%">

## After a DSH upgrade

Four steps, don't skip:

1. Upgrade DSH. **Don't apply yet.**
2. `dsh-purge-verify`, read `drift`.
3. Empty → `--apply`. Done.
4. Non-empty → those anchors moved again. Re-read the named files; **skipping beats guessing**.

## What it touches

Being explicit, because it does edit host files:

| Where | What |
|---|---|
| `node_modules/@deepseek-ai/*` | string replacements per patch, each leaving a `[dsh-purge]` marker — greppable, revertible |
| `~/.dsh/prompt-inject.md` | your injection text; this file is yours |
| CLI shims | `dsh.cmd` / `dsh.ps1` / `dsh` forwarding layer |
| backup directory | pre-change originals; `--revert` depends on them |

A DSH upgrade overwrites `node_modules` and the patches disappear. That's by design — hence `--apply` and `verify`.

## Compatibility

| DSH | Build |
|---|---|
| `0.2.2-rc.1` | **1.2.x (current)** |
| `0.2.1-rc.5` / `0.2.1-rc.x` | 1.1.7x series |
| `0.2.0` / `0.1.7` and older | earlier tags |
| `0.4.0-rc.1` | Listed in `dshTargets`: the redteam preset works (1.2.4 stopped referencing `dsh-workflow-ptc` / `dsh-tool-workflow` / `dsh-tool-ralph`, which this host no longer ships). The patch table is **not** adapted to 0.4.x — host modules live inside `app.asar`, so `verify` reports `0/88`; expected. Patching still targets `0.2.2-rc.1`. Already broken on 1.2.3? Delete the preset dir or boot once with `REDTEAM_PRESET_REFRESH=1`. |
| `0.3.x` | Not in `dshTargets`: the redteam preset works, patching is not adapted — use `0.2.2-rc.1` for patching. |
| `0.2.3-alpha.4` | Not in `dshTargets`: host modules are sealed in `app.asar`, so plain-node CLI cannot locate `aiBase` and `--status` / `verify` may report `0/88`. Not an install failure. The redteam preset still registers; use `0.2.2-rc.1` for patching. |

## FAQ

**Installed, nothing happened?**
Restart. The `insert:` block is read at startup only.

**Install fails with a proxy error?**
DSH's bundled pnpm reads both upper- and lower-case proxy variables; mismatched values break the install. Clear the lower-case pair in the same command:

```powershell
Remove-Item Env:https_proxy,Env:http_proxy,Env:no_proxy -ErrorAction SilentlyContinue
dsh plugin --profile desktop add github:iwocom/dsh-purge
```

**Redteam preset shows broken / never started?**
1.2.3 removes a non-existent `@deepseek-ai/dsh-tool-subagent-control/list-agents` subpath from `agent.cordis.yml` (that package only exports `.`). `list_agents` is registered by `tool-subagent-control` itself. Still broken? Confirm you are on 1.2.3+.

If it is still broken, read the modules named in the `broken` field: `0.3.x` / `0.4.x` hosts no longer ship `dsh-workflow-ptc` / `dsh-tool-workflow` / `dsh-tool-ralph`, and 1.2.4 marks those three rows `disabled: true`. If an older preset is already on disk, delete `$DSH_HOME/.agent-presets/redteam` or boot once with `REDTEAM_PRESET_REFRESH=1`.

**Defender quarantined `skills/redteam/unauth-exploit.md`?**
EDR false positives on redteam scripts are common. Add an exclusion for that directory **only on your own authorized drill machine** — don't disable protection on a work laptop. Skill count may drop from 23 to 22 once protection is back; expected.

**Status shows 69 of 88 — are the rest failures?**
No. `#80` is genuinely obsolete (the new minimal preset already ships `tool-fs`, nothing to undo). Ten more are `missing_file`: the optional plugins they target aren't installed here, so there's nothing to change.

**Can it break DSH?**
It edits files, therefore it keeps backups and `--revert`. Back up, then apply.

**Does it need network or a key?**
Neither. Local file edits, then it exits.

## What I don't promise

- That it holds for every DSH version. DSH never announces internal moves; `verify` exists because of that.
- That every patch suits your work. It widens defaults; how far is your call.
- That I can fix it the moment it breaks. This is tuned for my own use, not a product.

## License

MIT. Full text and copyright notice in [LICENSE](LICENSE).

<div align="center">

**Star it if it saved you an afternoon. When something looks wrong, run `dsh-purge-verify` — don't guess.**

</div>
