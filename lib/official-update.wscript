// Placeholders are filled by official-update.js (strictly 7-bit ASCII for WSH).
// Quit ALL processes under installDir, run NSIS installer, pre-apply patches offline, then reopen.
var exe = __EXE_JSON__;
var installer = __INSTALLER_JSON__;
var resources = __RESOURCES_JSON__;
var installDir = __INSTALL_DIR_JSON__;
if (installDir.length > 3) installDir = installDir.replace(/[\\\/]+$/, '');
var logPath = __LOG_JSON__;
var fso = new ActiveXObject('Scripting.FileSystemObject');
var sh = new ActiveXObject('WScript.Shell');
var wmi = GetObject('winmgmts:\\\\.\\root\\cimv2');
function z(n) { return (n < 10 ? '0' : '') + n; }
function stamp() { var d = new Date(); return d.getFullYear() + '-' + z(d.getMonth() + 1) + '-' + z(d.getDate()) + 'T' + z(d.getHours()) + ':' + z(d.getMinutes()) + ':' + z(d.getSeconds()); }
function log(m) { try { var f = fso.OpenTextFile(logPath, 8, true); f.WriteLine(stamp() + ' ' + m); f.Close(); } catch (e) {} }
function norm(p) { return String(p || '').replace(/\//g, '\\').toLowerCase(); }
function samePath(a, b) { return norm(a) === norm(b); }
function underInstallDir(p) {
  var np = norm(p);
  var nd = norm(installDir);
  if (!np || !nd) return false;
  return np === nd || np.indexOf(nd + '\\') === 0;
}
function pids() {
  var out = [];
  try {
    var e = new Enumerator(wmi.ExecQuery("SELECT ProcessId, Name, ExecutablePath FROM Win32_Process WHERE ExecutablePath IS NOT NULL"));
    for (; !e.atEnd(); e.moveNext()) {
      var p = e.item();
      var nm = String(p.Name || '').toLowerCase();
      if (nm === 'wscript.exe' || nm === 'cscript.exe') continue;
      if (samePath(p.ExecutablePath, exe) || underInstallDir(p.ExecutablePath)) out.push(p.ProcessId);
    }
  } catch (qe) { log('pids-err ' + (qe && qe.message ? qe.message : qe)); }
  return out;
}
function detachJunction(dir) {
  if (!dir) return;
  try { sh.Run('cmd.exe /d /c rmdir "' + dir + '\\runtime"', 0, true); } catch (de) {}
}
function fileSize(fp) { if (!fso.FileExists(fp)) return -1; return fso.GetFile(fp).Size; }
function fileStamp(fp) { if (!fso.FileExists(fp)) return ''; return String(fso.GetFile(fp).DateLastModified); }
log('update-begin');
WScript.Sleep(800);
var list = pids();
log('pids ' + list.join(','));
for (var i = 0; i < list.length; i++) sh.Run('taskkill.exe /F /T /PID ' + list[i], 0, true);
var deadline = new Date().getTime() + 20000;
var left = list;
while (new Date().getTime() < deadline) {
  left = pids();
  if (left.length === 0) break;
  for (var k = 0; k < left.length; k++) sh.Run('taskkill.exe /F /T /PID ' + left[k], 0, true);
  WScript.Sleep(250);
}
log('left ' + left.length);
var asar = resources + '\\app.asar';
var bak = asar + '.bak';
var appDir = resources + '\\app';
var movedApp = false;
var prev = '';
if (fso.FolderExists(appDir)) {
  prev = appDir + '.dshpurge-prev';
  if (fso.FolderExists(prev)) prev = appDir + '.dshpurge-prev-' + (new Date().getTime());
  for (var n = 0; n < 40; n++) {
    try { fso.MoveFolder(appDir, prev); movedApp = true; log('moved-app'); break; }
    catch (moveErr) { log('move-app ' + (moveErr && moveErr.message ? moveErr.message : moveErr)); WScript.Sleep(250); }
  }
}
var copiedAsar = false;
if (!fso.FileExists(asar) && fso.FileExists(bak)) {
  try { fso.CopyFile(bak, asar, true); copiedAsar = true; log('restored-asar'); }
  catch (restoreErr) { log('restore-asar ' + (restoreErr && restoreErr.message ? restoreErr.message : restoreErr)); }
}
var exeBeforeSize = fileSize(exe);
var exeBeforeStamp = fileStamp(exe);
var asarBeforeSize = fileSize(asar);
function runInstaller(updated) {
  var args = updated ? ' --updated /S /D=' : ' /S /D=';
  return sh.Run('"' + installer + '"' + args + installDir, 0, true);
}
var code = runInstaller(true);
log('installer ' + code);
var exeChanged = fileSize(exe) !== exeBeforeSize || fileStamp(exe) !== exeBeforeStamp;
var asarChanged = fileSize(asar) !== asarBeforeSize;
var ok = exeChanged || asarChanged;
log('changed exe=' + exeChanged + ' asar=' + asarChanged);
if (!ok) {
  code = runInstaller(false);
  log('installer-plain ' + code);
  exeChanged = fileSize(exe) !== exeBeforeSize || fileStamp(exe) !== exeBeforeStamp;
  asarChanged = fileSize(asar) !== asarBeforeSize;
  ok = exeChanged || asarChanged;
  log('changed-plain exe=' + exeChanged + ' asar=' + asarChanged);
}
if (!ok) {
  if (copiedAsar && fso.FileExists(asar)) {
    try { fso.DeleteFile(asar, true); log('rehid-asar'); } catch (hideErr) { log('rehid-asar ' + hideErr); }
  }
  if (movedApp && prev && fso.FolderExists(prev)) {
    if (fso.FolderExists(appDir)) {
      detachJunction(appDir);
      try { fso.DeleteFolder(appDir, true); log('cleared-recreated-app'); } catch (clearErr) { log('cleared-recreated-app ' + clearErr); }
    }
    if (!fso.FolderExists(appDir)) {
      try { fso.MoveFolder(prev, appDir); log('restored-app'); } catch (backErr) { log('restored-app ' + backErr); }
    }
  }
  try { sh.Environment('PROCESS').Remove('ELECTRON_RUN_AS_NODE'); } catch (ignore) {}
  sh.Run('"' + exe + '"', 1, false);
  log('started-old');
} else {
  if (!movedApp && fso.FolderExists(appDir)) log('move-app-failed');
  // Kill any auto-started process from NSIS before offline reapply
  var postPids = pids();
  for (var j = 0; j < postPids.length; j++) sh.Run('taskkill.exe /F /T /PID ' + postPids[j], 0, true);
  var offlineDone = false;
  try {
    var userProfile = sh.ExpandEnvironmentStrings('%USERPROFILE%');
    var dshHome = sh.ExpandEnvironmentStrings('%DSH_HOME%');
    if (!dshHome || dshHome === '%DSH_HOME%') dshHome = userProfile + '\\.dsh';
    var nodeExe = resources + '\\runtime\\primary-runtime\\dependencies\\node\\bin\\node.exe';
    if (!fso.FileExists(nodeExe)) nodeExe = dshHome + '\\dsh-runtimes\\dsh-primary-runtime\\dependencies\\node\\bin\\node.exe';
    var candidates = [
      dshHome + '\\profiles\\desktop\\node_modules\\dsh-purge\\lib\\offline-reapply.mjs',
      dshHome + '\\plugins\\dsh-purge\\lib\\offline-reapply.mjs',
      dshHome + '\\profiles\\web\\node_modules\\dsh-purge\\lib\\offline-reapply.mjs'
    ];
    var helper = '';
    for (var c = 0; c < candidates.length; c++) { if (fso.FileExists(candidates[c])) { helper = candidates[c]; break; } }
    if (fso.FileExists(nodeExe) && helper) {
      var rCode = sh.Run('"' + nodeExe + '" "' + helper + '" "' + exe + '" "' + installDir + '" "' + dshHome + '"', 0, true);
      log('offline-reapply ' + rCode);
      if (rCode === 0) offlineDone = true;
    } else {
      log('offline-reapply-skip');
    }
  } catch (offErr) { log('offline-reapply-err ' + (offErr && offErr.message ? offErr.message : offErr)); }
  if (!offlineDone) {
    try {
      var marker = fso.CreateTextFile(resources + '\\dsh-purge-reapply-asar', true);
      marker.WriteLine('1');
      marker.Close();
      log('marker');
    } catch (markerErr) { log('marker ' + markerErr); }
  }
  try { sh.Environment('PROCESS').Remove('ELECTRON_RUN_AS_NODE'); } catch (ignore2) {}
  sh.Run('"' + exe + '"', 1, false);
  log('started');
}
