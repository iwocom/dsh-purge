#!/usr/bin/env node
// 读回校验 CLI：node bin/dsh-purge-verify.mjs [--json]
// 退出码：0 = 全部有据可查；1 = 有「声称成功但磁盘无证据」的补丁。
import process from "node:process";
import { auditReport, drift } from "../lib/verify.mjs";

const asJson = process.argv.includes("--json");
const report = await auditReport();

if (asJson) {
  console.log(JSON.stringify(report, null, 2));
} else {
  const s = report.self;
  console.log(`dsh-purge ${s?.version ?? "?"}  (dshTarget ${s?.dshTarget ?? "?"})`);
  console.log(`core.js sha256 = ${s?.core_sha256 ?? "?"}`);
  console.log(`宿主 aiBase      = ${report.ai_base ?? "未定位"}`);
  console.log(`宿主 dsh 版本    = ${report.host_dsh_version ?? "?"}`);
  console.log(`账本             = ${Object.entries(report.tally).map(([k, v]) => `${k} ${v}`).join(" / ")}`);
  const bad = drift(report.rows);
  if (bad.length === 0) {
    console.log("结论             = 全部补丁有磁盘证据");
  } else {
    console.log(`结论             = ${bad.length} 条没有磁盘证据：`);
    for (const r of bad) console.log(`  #${r.id} ${r.name} → ${r.status}${r.files.length ? "  " + r.files.join(", ") : ""}`);
  }
}

process.exit(drift(report.rows).length === 0 ? 0 : 1);
