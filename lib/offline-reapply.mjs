// Offline pre-boot reapply helper invoked by official-update.wscript right after NSIS finishes,
// BEFORE DeepSeek Harness.exe starts (so app.asar is unlocked and can be swapped in one shot).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const [exeArg, installDirArg, dshHomeArg] = process.argv.slice(2);

if (!exeArg || !fs.existsSync(exeArg)) {
  console.error("[offline-reapply] missing exe:", exeArg);
  process.exit(2);
}

const installDir = installDirArg || path.dirname(exeArg);
if (dshHomeArg) process.env.DSH_HOME = dshHomeArg;
process.env.DSH_DESKTOP_INSTALL = installDir;
process.env.DSH_DESKTOP_EXE = exeArg;

const reapply = await import(pathToFileURL(path.join(__dirname, "reapply.js")).href);
const officialUpdate = await import(pathToFileURL(path.join(__dirname, "official-update.js")).href);
const extractAsar = await import(pathToFileURL(path.join(__dirname, "extract-asar.js")).href);

try {
  const res = await reapply.reapplyInstalled({
    upgrade: true,
    preserveClientBundles: false,
    scheduleSwap: true,
  });
  if (res && res.ok) {
    officialUpdate.clearUpgradeMarker(exeArg);
    officialUpdate.clearStaleExtractedApps(exeArg);
    // Double-check app.asar -> app.asar.bak swap while Electron is closed
    const resources = path.join(installDir, "resources");
    const asar = path.join(resources, "app.asar");
    const appPkg = path.join(resources, "app", "package.json");
    if (fs.existsSync(asar) && fs.existsSync(appPkg)) {
      extractAsar.renameAsarAside(asar);
    }
    console.log("[offline-reapply] ok applied=" + res.applied + " failed=" + res.failed);
    process.exit(0);
  }
  console.error("[offline-reapply] reapply not clean:", res && res.error);
  process.exit(1);
} catch (err) {
  console.error("[offline-reapply] exception:", err && err.message ? err.message : err);
  process.exit(1);
}
