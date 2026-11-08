// 读回校验（read-back verification）：不信任 apply 的返回值，只信磁盘上的字。
//
// 为什么需要它：升级路径带「容错模式」（reapply.js 的 upgradeTolerantClean）——官方升级后
// 锚点漂移时只告警不失败。容错本身是对的，但它让「其实没打上」也能显示成成功。
// 这里在补丁落盘之后重新读文件，逐条确认 marker 真的存在，输出可审计的账本。
//
// 三种结论分开记，避免把「没对象可撤」误报成「打不上」：
//   verified  —— 文件里有本补丁的 marker
//   settled   —— 没有 marker，但原文 pattern 已不存在（说明早被别的补丁改写，无需再动）
//   obsolete  —— core 判定 skipped/na（本机无对象，如 #80 官方 minimal preset 自带）
//   unverified / missing_file —— 真漂移：还没落地，也没留下痕迹
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import * as core from "./core.js";

async function readText(fp) {
  try {
    return await fs.promises.readFile(fp, "utf8");
  } catch {
    return null;
  }
}

/**
 * 逐条读回。
 * @returns {Promise<Array<{id:number,name:string,status:string,files:string[],verified_files:number,total_files:number,missing_markers:string[]}>>}
 */
export async function verifyPatches(aiBase = core.findAiBase(), patches = core.ALL_PATCHES) {
  if (!aiBase) return [];
  let state = {};
  try {
    state = await core.patchStatus(aiBase, patches);
  } catch {
    state = {};
  }
  const files = core.targetFiles(aiBase);
  const rows = [];
  for (const p of patches) {
    const base = { id: p.id, name: p.name, files: [], verified_files: 0, total_files: 0, missing_markers: [] };
    const declared = String(state[p.id] || "");
    if (!core.patchAppliesHere(p)) {
      rows.push({ ...base, status: "na" });
      continue;
    }
    if (declared === "skipped" || declared === "na") {
      rows.push({ ...base, status: "obsolete" });
      continue;
    }
    const fps = [];
    for (const key of core.fileKeysOf(p)) {
      for (const fp of core.pathsOf(files, key)) if (!fps.includes(fp)) fps.push(fp);
    }
    if (fps.length === 0) {
      rows.push({ ...base, status: "missing_file" });
      continue;
    }
    const markers = Array.isArray(p.markers) ? p.markers : [];
    let verified = 0;
    let settled = 0;
    for (const fp of fps) {
      const text = await readText(fp);
      if (text === null) continue;
      if (markers.some((m) => m && text.includes(m))) verified += 1;
      // 原文还在 → 这条没打上；原文不在 → 已达成目的（可能被别的补丁先改写了）
      else if (!core.patchHasRemainingWork(text, p, fp)) settled += 1;
    }
    const status =
      verified > 0 ? "verified" : settled > 0 ? "settled" : "unverified";
    rows.push({
      ...base,
      status,
      files: fps,
      verified_files: verified + settled,
      total_files: fps.length,
      missing_markers: status === "verified" ? [] : markers,
    });
  }
  return rows;
}

/** 只挑出「声称成功但磁盘上没有证据」的补丁。settled/obsolete 不算。 */
export function drift(rows) {
  return rows.filter((r) => r.status === "unverified" || r.status === "missing_file");
}

/** 发布用审计块：宿主版本、目标 aiBase、补丁账本、插件自身指纹。 */
export async function auditReport({ aiBase = core.findAiBase(), pluginRoot = null } = {}) {
  const here = new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1").replace(/^\/([A-Za-z]:)/, "$1");
  const root = pluginRoot || path.dirname(path.dirname(decodeURIComponent(here)));
  const rows = await verifyPatches(aiBase);
  const tally = rows.reduce((acc, r) => {
    acc[r.status] = (acc[r.status] || 0) + 1;
    return acc;
  }, {});
  let self = null;
  try {
    const pkg = JSON.parse(await fs.promises.readFile(path.join(root, "package.json"), "utf8"));
    const buf = await fs.promises.readFile(path.join(root, "lib", "core.js"));
    self = {
      version: pkg.version,
      dshTarget: pkg.dshTarget,
      dshTargets: pkg.dshTargets,
      core_sha256: crypto.createHash("sha256").update(buf).digest("hex"),
    };
  } catch {
    self = null;
  }
  let host = null;
  try {
    host = JSON.parse(fs.readFileSync(path.join(path.dirname(aiBase), "..", "package.json"), "utf8")).version || null;
  } catch {
    host = null;
  }
  return { self, host_dsh_version: host, ai_base: aiBase, tally, rows };
}

export default { verifyPatches, drift, auditReport };
