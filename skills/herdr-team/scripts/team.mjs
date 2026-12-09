#!/usr/bin/env node
// Herdr team: one orchestrator + up to 4 Claude workers in a 2x2 grid, in the Herdr Windows app.
//   node team.mjs up --name MyApp --repo C:/code/my-app --lanes api,web,data,tests [--lead self|new]
//   node team.mjs status --wt-root <dir>
//   node team.mjs down --wt-root <dir>             (kills the team's terminals, removes its tabs; worktrees and sessions stay)
//   node team.mjs lock run --owner perf -- <cmd>   (machine-wide lock for heavy jobs; always released)
//   node team.mjs lock status | lock break
import { spawnSync } from "node:child_process";
import { randomBytes, randomUUID } from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

// Herdr's CLI: HC_EXE, else the Windows app's default install, else `hc` on PATH.
const HC_DEFAULT = path.join(process.env.LOCALAPPDATA ?? "", "Programs", "herdr-core", "hc.exe");
const HC = process.env.HC_EXE || (fs.existsSync(HC_DEFAULT) ? HC_DEFAULT : "hc");
// One heavy-job lock per team, so two teams never wait on each other (at most one heavy job per team).
// TEAM_LOCK, else the "lock" in the nearest .team.json above the cwd, else a shared default.
function teamLock(dir = process.cwd()) {
  for (let d = path.resolve(dir); ; d = path.dirname(d)) {
    const f = path.join(d, ".team.json");
    if (fs.existsSync(f)) { const l = JSON.parse(fs.readFileSync(f, "utf8")).lock; if (l) return l; }
    if (path.dirname(d) === d) return null;
  }
}
const FOUND_LOCK = process.env.TEAM_LOCK || teamLock();
const LOCK = FOUND_LOCK || path.join(os.tmpdir(), "herdr-team-heavy.lock");
const SKILL = path.dirname(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, "$1")));
const fwd = (p) => p.replace(/\\/g, "/");
const die = (m) => (console.error("team: " + m), process.exit(1));
const hex = () => randomBytes(16).toString("hex");

function args(argv) {
  const o = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--") { o.rest = argv.slice(i + 1); break; }
    if (argv[i].startsWith("--")) o[argv[i].slice(2)] = argv[i + 1]?.startsWith("--") || argv[i + 1] === undefined ? true : argv[++i];
    else o._.push(argv[i]);
  }
  return o;
}

function run(cmd, a, opts = {}) {
  const r = spawnSync(cmd, a, { encoding: "utf8", ...opts });
  if (r.status !== 0 && !opts.ok) die(`${cmd} ${a.join(" ")} failed: ${r.stderr || r.stdout}`);
  return (r.stdout || "").trim();
}
const hc = (...a) => run(HC, a);
const live = () => JSON.parse(hc("ls", "--json")).terminals.filter((t) => t.state === "live");

function rpc(method, params) {
  const out = run(HC, ["connect"], { input: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }) + "\n" });
  const msg = JSON.parse(out.split("\n").pop());
  if (msg.error) throw Object.assign(new Error(msg.error.message), { kind: msg.error.data?.kind });
  return msg.result;
}

// ---- lock ---------------------------------------------------------------------------------------------------------
function lockInfo() {
  if (!fs.existsSync(LOCK)) return null;
  let owner = {};
  try { owner = JSON.parse(fs.readFileSync(path.join(LOCK, "owner.json"), "utf8")); } catch {}
  const mins = Math.round((Date.now() - fs.statSync(LOCK).mtimeMs) / 60000);
  return { ...owner, minutes: mins };
}

function lock(o) {
  const sub = o._[1];
  if (sub === "status") return console.log(JSON.stringify(lockInfo() ?? { free: true }));
  if (sub === "break") {
    // Outside a team folder the fallback is the shared default lock; never break another team's lock by accident.
    if (!FOUND_LOCK) die(`no .team.json above ${process.cwd()} and no TEAM_LOCK; run 'lock break' from the team's folder`);
    fs.rmSync(LOCK, { recursive: true, force: true });
    return console.log(`lock removed: ${LOCK}`);
  }
  if (sub !== "run" || !o.rest?.length) die("usage: lock run --owner <lane> -- <command>");
  let told = false;
  for (;;) {
    try { fs.mkdirSync(LOCK); break; } catch {
      const i = lockInfo();
      if (!told || i?.minutes % 15 === 0) {
        console.error(`team: waiting for the heavy-job lock (held by ${i?.owner ?? "unknown"} for ${i?.minutes ?? "?"} min${i?.minutes > 90 ? "; looks stale, ask the lead before 'lock break'" : ""})`);
        told = true;
      }
      Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 15000);
    }
  }
  const token = `${process.pid}-${Date.now()}`;
  fs.writeFileSync(path.join(LOCK, "owner.json"), JSON.stringify({ owner: o.owner ?? "?", cmd: o.rest.join(" "), since: new Date().toISOString(), token }));
  // Release only our own lock: if it was broken and someone else took it, leave theirs alone.
  const free = () => { if (lockInfo()?.token === token) fs.rmSync(LOCK, { recursive: true, force: true }); };
  for (const s of ["SIGINT", "SIGTERM", "SIGHUP"]) process.on(s, () => (free(), process.exit(130)));
  let code = 1;
  try { code = spawnSync(o.rest.join(" "), { shell: true, stdio: "inherit" }).status ?? 1; } finally { free(); }
  process.exit(code);
}

// ---- team ---------------------------------------------------------------------------------------------------------
const stateFile = (root) => path.join(root, ".team.json");
const load = (root) => (fs.existsSync(stateFile(root)) ? JSON.parse(fs.readFileSync(stateFile(root), "utf8")) : null);
const sessionExists = (id) =>
  fs.readdirSync(path.join(os.homedir(), ".claude", "projects")).some((d) => fs.existsSync(path.join(os.homedir(), ".claude", "projects", d, id + ".jsonl")));

function grid(terms) {
  const block = (t, w) => ({ type: "block", id: "p" + hex(), content: { terminal: t }, size: { weight: w } });
  if (terms.length < 4) return terms.map((t) => block(t, 1 / terms.length));
  const col = (a, b) => ({ type: "column", id: "p" + hex(), size: { weight: 0.5 }, children: [block(a, 0.5), block(b, 0.5)] });
  return [col(terms[0], terms[1]), col(terms[2], terms[3])];
}

function layout(st, leadAddr, workerAddrs, selfLead) {
  for (let attempt = 0; attempt < 3; attempt++) {
    const { value: doc, version } = rpc("doc.get", { name: "herdr-app" });
    const tab = (id, name, children) => ({ id, name, root: { type: "row", id, children } });
    let space = doc.spaces.find((s) => s.id === st.spaceId);
    if (selfLead) space = doc.spaces.find((s) => JSON.stringify(s).includes(`"terminal":"${leadAddr}"`)) ?? space;
    if (!space) {
      space = { folder: st.repo.replace(/\//g, "\\"), id: "sp" + hex(), name: st.name, tabs: [] };
      doc.spaces.push(space);
    }
    st.spaceId = space.id;
    const put = (key, name, children) => {
      const id = st.tabs[key] && space.tabs.some((t) => t.id === st.tabs[key]) ? st.tabs[key] : "tb" + hex();
      st.tabs[key] = id;
      const t = tab(id, name, children);
      const i = space.tabs.findIndex((x) => x.id === id);
      i >= 0 ? (space.tabs[i] = t) : space.tabs.push(t);
    };
    if (!selfLead) put("lead", `${st.name} Orchestrator`, grid([leadAddr]));
    put("workers", `${st.name} Workers`, grid(workerAddrs));
    try { return rpc("doc.set", { name: "herdr-app", value: doc, version }); } catch (e) { if (e.kind !== "conflict") throw e; }
  }
  die("layout: doc.set kept conflicting");
}

function spawnMember(st, key, cwd, title, prompt, parent) {
  const known = st.sessions[key];
  const resume = known && sessionExists(known);
  const sid = resume ? known : randomUUID();
  st.sessions[key] = sid;
  const a = ["run", "--bg", "--json", "--name", `${st.prefix}-${key}`, "--cwd", fwd(cwd)];
  a.push(...(parent ? ["--parent", parent, "--outlive-parent"] : ["--no-parent"]));
  a.push("claude", "-n", title, "--model", st.model, "--effort", st.effort, "--permission-mode", "auto");
  a.push("--append-system-prompt", st.sys[key]);
  a.push(...(resume ? ["--resume", sid] : ["--session-id", sid, prompt]));
  return { addr: JSON.parse(run(HC, a)).address, resumed: resume };
}

function up(o) {
  if (!o.name || !o.repo || !o.lanes) die("up needs --name, --repo and --lanes a,b,c,d");
  const repo = fwd(path.resolve(o.repo));
  const root = fwd(path.resolve(o["wt-root"] ?? repo + "-wt"));
  const lanes = String(o.lanes).split(",").map((s) => s.trim()).filter(Boolean);
  if (lanes.length > 4) die("4 workers at most: the grid is 2x2, and a 5th agent running builds strains a 32 GB machine");
  const selfLead = (o.lead ?? "self") === "self";
  if (selfLead && !process.env.HC_TERMINAL_ID) die("--lead self needs to run inside a Herdr terminal (HC_TERMINAL_ID unset)");
  fs.mkdirSync(path.join(root, "tasks"), { recursive: true });
  fs.mkdirSync(path.join(root, "reports"), { recursive: true });

  const st = load(root) ?? { name: o.name, prefix: o.prefix ?? o.name.toLowerCase().replace(/[^a-z0-9]/g, "").slice(0, 8), tabs: {}, sessions: {} };
  Object.assign(st, { name: o.name, repo, root, lanes, model: o.model ?? st.model ?? "claude-opus-5-5", effort: o.effort ?? st.effort ?? "high" });
  if (o.prefix) st.prefix = o.prefix;
  st.lock = fwd(o.lock ?? st.lock ?? path.join(os.tmpdir(), `${st.prefix}-heavy.lock`));

  const base = o.base ?? (run("git", ["-C", repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"], { ok: true }) || "HEAD");
  if (base.startsWith("origin/")) run("git", ["-C", repo, "fetch", "-q", "origin"]);
  for (const l of lanes) {
    const wt = path.join(root, l);
    if (!fs.existsSync(wt)) run("git", ["-C", repo, "worktree", "add", "-q", "--detach", fwd(wt), base]);
  }

  const team = fwd(path.join(root, "TEAM.md"));
  if (!fs.existsSync(team)) {
    const tpl = fs.readFileSync(path.join(SKILL, "templates", "TEAM.md"), "utf8");
    fs.writeFileSync(team, tpl.replaceAll("{{NAME}}", st.name).replaceAll("{{ROOT}}", root).replaceAll("{{REPO}}", repo)
      .replaceAll("{{BASE}}", base).replaceAll("{{TEAM}}", fwd(path.join(SKILL, "scripts", "team.mjs"))).replaceAll("{{LOCK}}", st.lock).replaceAll("{{HC}}", fwd(HC)));
  }

  const terms = live();
  const byName = (n) => terms.find((t) => t.name === n);
  let leadAddr = selfLead ? process.env.HC_TERMINAL_ID : byName(`${st.prefix}-lead`)?.address;
  const leadName = selfLead ? leadAddr : `${st.prefix}-lead`;
  st.sys = { lead: `You are the orchestrator of the Herdr team ${st.name}. Team protocol: ${team} (re-read it after any compaction).` };
  for (const l of lanes)
    st.sys[l] = `You are worker ${l} in the Herdr team ${st.name}; your lead is ${leadName}. Team protocol: ${team} (re-read it before each task and after any compaction). Report only with: hc send ${leadName} '[${l}] ...'.`;
  const report = [];
  if (!leadAddr) {
    const brief = o.brief ? ` Then read ${fwd(path.resolve(o.brief))}.` : "";
    const r = spawnMember(st, "lead", repo, `${st.name} Orchestrator`, `Read ${team} in full and follow its lead section.${brief} Your workers are starting in the ${st.name} Workers tab.`, null);
    leadAddr = r.addr;
    report.push(`lead ${leadAddr}${r.resumed ? " (resumed)" : ""}`);
  }
  const workers = lanes.map((l) => {
    const t = byName(`${st.prefix}-${l}`);
    if (t) return (report.push(`${l} ${t.address} (already live)`), t.address);
    const r = spawnMember(st, l, path.join(root, l), `${st.name} ${l}`, `Read ${team}, then reply with one line: ready. Wait for tasks from ${leadName}.`, selfLead ? leadAddr : `${st.prefix}-lead`);
    report.push(`${l} ${r.addr}${r.resumed ? " (resumed)" : ""}`);
    return r.addr;
  });
  layout(st, leadAddr, workers, selfLead);
  fs.writeFileSync(stateFile(root), JSON.stringify(st, null, 2));
  console.log(`team ${st.name} up in ${root}: ${report.join(", ")}`);
}

function status(o) {
  const st = load(fwd(path.resolve(o["wt-root"] ?? "."))) ?? die("no .team.json there; pass --wt-root");
  const terms = live();
  for (const k of ["lead", ...st.lanes]) {
    const t = terms.find((x) => x.name === `${st.prefix}-${k}`);
    console.log(`${k.padEnd(10)} ${t ? `${t.address} ${t.status ?? "?"}` : "not running"}`);
  }
  console.log(`lock       ${JSON.stringify(lockInfo() ?? "free")}`);
}

function down(o) {
  const root = fwd(path.resolve(o["wt-root"] ?? "."));
  const st = load(root) ?? die("no .team.json there; pass --wt-root");
  for (const k of ["lead", ...st.lanes]) run(HC, ["kill", `${st.prefix}-${k}`], { ok: true });
  const { value: doc, version } = rpc("doc.get", { name: "herdr-app" });
  const space = doc.spaces.find((s) => s.id === st.spaceId);
  if (space) {
    space.tabs = space.tabs.filter((t) => !Object.values(st.tabs).includes(t.id));
    if (!space.tabs.length) doc.spaces = doc.spaces.filter((s) => s !== space);
    rpc("doc.set", { name: "herdr-app", value: doc, version });
  }
  st.tabs = {};
  fs.writeFileSync(stateFile(root), JSON.stringify(st, null, 2));
  console.log(`team ${st.name} down; worktrees and sessions kept (up resumes them)`);
}

const o = args(process.argv.slice(2));
const cmd = { up, status, down, lock }[o._[0]];
cmd ? cmd(o) : die("commands: up | status | down | lock run|status|break");
