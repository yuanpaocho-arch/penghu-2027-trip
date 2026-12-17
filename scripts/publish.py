#!/usr/bin/env python3
"""One-command verification, GitHub Pages publish, and Google Drive sync tool for 2027 Penghu Trip."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPO_OWNER = "yuanpaocho-arch"
REPO_NAME = "penghu-2027-trip"
SITE_BASE_URL = f"https://{REPO_OWNER}.github.io/{REPO_NAME}/"
DEFAULT_GIT_NAME = "yuanpaocho-arch"
DEFAULT_GIT_EMAIL = "356829342+yuanpaocho-arch@users.noreply.github.com"
DEFAULT_AGY_ACCOUNT = "yuanpaocho@gmail.com"
SYNC_PROGRESS_DRIVE_ID = "1nT4G2AL0V_t7zB42_5w6iuCcZIe43QC8"
DEFAULT_ENDPOINT = (
    "https://script.google.com/macros/s/"
    "AKfycbxbRybRTV-CIWjUmzzKdItq3iZ3lJe8YeQYEAVH4HhqocDA-mpplr6eztToocuz3qzO/exec"
)

REQUIRED_SITE_FILES = (
    "index.html",
    "README.md",
    "google-apps-script-sync.gs",
    "og-cover.jpg",
    "apple-touch-icon.png",
    "penghu-2027-3d2n.ics",
    "penghu-2027-4d3n.ics",
)

ZIP_ENTRIES = (
    ("index.html", "penghu-2027-site/index.html"),
    ("README.md", "penghu-2027-site/README-DEPLOY.md"),
    ("google-apps-script-sync.gs", "penghu-2027-site/google-apps-script-sync.gs"),
    ("og-cover.jpg", "penghu-2027-site/og-cover.jpg"),
    ("apple-touch-icon.png", "penghu-2027-site/apple-touch-icon.png"),
    ("penghu-2027-3d2n.ics", "penghu-2027-site/penghu-2027-3d2n.ics"),
    ("penghu-2027-4d3n.ics", "penghu-2027-site/penghu-2027-4d3n.ics"),
)

NODE_VERIFY_SCRIPT = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

const htmlPath = process.argv[1];
const defaultEp = process.argv[2];
const html = fs.readFileSync(htmlPath, "utf8");

const requiredTokens = [
  "og:image",
  "og-cover.jpg",
  "apple-touch-icon",
  defaultEp,
  'id="sync-advanced-details"',
  'id="reset-active-voter-btn"',
  "window.confirm(",
  'id="phased-booking-card"',
  "耳塞＋眼罩",
  "penghu2027",
];
for (const tok of requiredTokens) {
  assert(html.includes(tok), "Missing expected token in index.html: " + tok);
}

// Verify deprecated/closed entities are not promoted as active options
assert(!html.includes("玉冠嫩仙草（必吃"), "Closed seasonal shop Yukuan should not be active recommendation");
assert(!html.includes("布袋港搭船"), "Winter-suspended Budai ferry must not be recommended");

const scripts = [];
const re = /<script\b([^>]*)>([\s\S]*?)<\/script>/gi;
let m;
while ((m = re.exec(html)) !== null) {
  const attrs = m[1] || "";
  if (attrs.includes('type="application/json"')) {
    JSON.parse(m[2]);
    continue;
  }
  if (m[2].trim()) scripts.push(m[2]);
}
assert(scripts.length >= 3, "Expected at least 3 non-empty JS <script> blocks");
scripts.forEach((src, idx) => new vm.Script(src, { filename: `script_${idx}.js` }));

const syncSrc = scripts.find((s) => s.includes("createSyncManager") && s.includes("DEFAULT_ROOM"));
assert(syncSrc, "PenghuSync script block not found");

const storeMap = Object.create(null);
const storage = {
  getItem: (k) => (Object.prototype.hasOwnProperty.call(storeMap, k) ? storeMap[k] : null),
  setItem: (k, v) => { storeMap[k] = String(v); },
  removeItem: (k) => { delete storeMap[k]; },
};
const fetched = [];
const ctx = {
  URL, Promise, Date, Math, Number, String, Boolean, Array, Object, JSON,
  encodeURIComponent, decodeURIComponent, isFinite,
  setTimeout, clearTimeout, setInterval, clearInterval,
  location: { search: "", hash: "" },
  localStorage: storage,
  document: { hidden: false, addEventListener: () => {}, removeEventListener: () => {} },
  addEventListener: () => {}, removeEventListener: () => {},
  fetch: (url, init) => {
    fetched.push({ url, method: (init && init.method) || "GET" });
    return Promise.resolve({
      ok: true,
      status: 200,
      json: () => Promise.resolve({
        ok: true, room: "penghu2027", serverTime: Date.now(),
        voters: {}, checklist: {}, calcConfig: null, calcUpdatedAt: 0,
      }),
    });
  },
};
ctx.window = ctx;
ctx.globalThis = ctx;
vm.runInNewContext(syncSrc, ctx);

(async () => {
  const mgr = ctx.PenghuSync.createSyncManager({
    storage,
    storageKey: "penghu_2027_sync_cfg_v2",
    defaultEndpoint: defaultEp,
    defaultPollMs: 10000,
  });
  await new Promise((r) => setTimeout(r, 20));
  const st = mgr.getState();
  assert.strictEqual(st.isConfigured, true);
  assert.strictEqual(st.endpoint, defaultEp);
  assert.strictEqual(st.room, "penghu2027");
  assert.strictEqual(mgr.buildSyncParams(), "");
  assert(fetched.some((f) => f.method === "GET" && f.url.startsWith(defaultEp + "?room=penghu2027")));
  mgr.destroy();
  console.log("SITE_VERIFY_OK (scripts=" + scripts.length + ")");
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""


class PublishError(RuntimeError):
    """Raised when any verification, git, Pages, or Drive step fails."""


def run_cmd(
    cmd: list[str],
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    capture: bool = True,
) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    merged_env.setdefault("PYTHONUTF8", "1")
    if env:
        merged_env.update(env)
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=merged_env,
        capture_output=capture,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        detail = ((proc.stderr or "") + "\n" + (proc.stdout or "")).strip()
        raise PublishError(f"指令失敗 ({' '.join(cmd)}):\n{detail}")
    return proc


def verify_site(repo_dir: Path) -> None:
    print("[1/4] 驗證本機網站成品...")
    for rel in REQUIRED_SITE_FILES:
        if not (repo_dir / rel).is_file():
            raise PublishError(f"缺少必要檔案：{repo_dir / rel}")

    res = run_cmd(
        ["node", "-e", NODE_VERIFY_SCRIPT, str(repo_dir / "index.html"), DEFAULT_ENDPOINT],
        cwd=repo_dir,
    )
    print(f"  {res.stdout.strip()}")


def git_commit_and_push(repo_dir: Path, message: str, dry_run: bool) -> str:
    print("[2/4] 檢查並推送 Git 至 GitHub...")
    status = run_cmd(["git", "status", "--porcelain"], cwd=repo_dir).stdout.strip()
    if status:
        if dry_run:
            print("  [dry-run] 偵測到未提交變更，略過 commit & push：")
            for line in status.splitlines():
                print(f"    {line}")
        else:
            run_cmd(["git", "add", "-A"], cwd=repo_dir)
            run_cmd(
                [
                    "git",
                    "-c", f"user.name={DEFAULT_GIT_NAME}",
                    "-c", f"user.email={DEFAULT_GIT_EMAIL}",
                    "commit",
                    "-m",
                    message,
                ],
                cwd=repo_dir,
            )
            run_cmd(["git", "push", "-u", "origin", "main"], cwd=repo_dir)
            print("  已提交並推送至 origin/main")
    else:
        print("  工作區乾淨，無需新增 commit")
        if not dry_run:
            ahead = run_cmd(
                ["git", "rev-list", "--count", "origin/main..HEAD"], cwd=repo_dir
            ).stdout.strip()
            if ahead.isdigit() and int(ahead) > 0:
                run_cmd(["git", "push", "-u", "origin", "main"], cwd=repo_dir)
                print("  已推送既有未推 commit 至 origin/main")

    return run_cmd(["git", "rev-parse", "HEAD"], cwd=repo_dir).stdout.strip()


def verify_github_pages(expected_commit: str) -> None:
    print("[3/4] 驗證 GitHub Pages 線上建置...")
    deadline = time.monotonic() + 120.0
    last_info: dict[str, str] = {}
    while True:
        raw = run_cmd(
            ["gh", "api", f"repos/{REPO_OWNER}/{REPO_NAME}/pages/builds/latest"]
        ).stdout
        last_info = json.loads(raw)
        status = last_info.get("status", "")
        commit = last_info.get("commit", "")
        if commit == expected_commit and status == "built":
            break
        if status == "errored":
            raise PublishError(f"GitHub Pages 建置失敗：{last_info}")
        if time.monotonic() >= deadline:
            raise PublishError(
                f"等候 GitHub Pages 建置逾時（預期 {expected_commit[:7]}，目前 {last_info}）"
            )
        time.sleep(5)

    for suffix in ("", "og-cover.jpg", "apple-touch-icon.png"):
        url = SITE_BASE_URL + suffix
        try:
            with urllib.request.urlopen(url, timeout=20) as resp:
                if resp.status != 200:
                    raise PublishError(f"線上網址回傳非 200 ({resp.status}): {url}")
        except urllib.error.URLError as exc:
            raise PublishError(f"無法連線驗證 {url}: {exc}") from exc

    print(f"  GitHub Pages 已上線（commit={expected_commit[:7]}, HTTP 200 OK）")


def download_sync_script(dest_path: Path, account: str) -> None:
    gdrive_bin = shutil.which("gdrive") or "gdrive"
    backoffs = [5, 10, 20, 30]
    env = {"AGY_ACCOUNT": account} if account else {}
    for attempt in range(len(backoffs) + 1):
        try:
            run_cmd(
                [gdrive_bin, "readonly", "download", SYNC_PROGRESS_DRIVE_ID, "--out", str(dest_path)],
                env=env,
            )
            return
        except PublishError as exc:
            msg = str(exc)
            if ("RATE_LIMIT_EXCEEDED" in msg or "rateLimitExceeded" in msg) and attempt < len(backoffs):
                time.sleep(backoffs[attempt])
                continue
            raise


def sync_to_drive(repo_dir: Path, args: argparse.Namespace) -> None:
    print(f"[4/4] 同步成品、研究檔與工具至 Google Drive（帳號：{args.account}）...")
    project_root = repo_dir.parent
    draft_dir = project_root / "preplan-draft"
    if not draft_dir.is_dir():
        sync_draft = project_root / "penghu-project-sync" / "preplan-draft"
        if sync_draft.is_dir():
            draft_dir = sync_draft

    with tempfile.TemporaryDirectory(prefix="penghu_publish_") as td:
        tmp_dir = Path(td)
        html_copy = tmp_dir / "penghu-2027-trip-site.html"
        zip_path = tmp_dir / "penghu-2027-site.zip"

        shutil.copy2(repo_dir / "index.html", html_copy)
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for src_rel, arc_name in ZIP_ENTRIES:
                zf.write(repo_dir / src_rel, arc_name)

        local_sync = project_root / "sync-progress.py"
        if args.sync_script:
            sync_script = Path(args.sync_script).resolve()
            if not sync_script.is_file():
                raise PublishError(f"找不到指定的 sync-progress.py：{sync_script}")
        else:
            if local_sync.is_file():
                sync_script = local_sync
            else:
                sync_script = tmp_dir / "sync-progress.py"
                download_sync_script(sync_script, args.account)

        push_cmd = [
            sys.executable,
            str(sync_script),
            "push",
            "--account",
            args.account,
            "--actor",
            args.actor,
            "--summary",
            args.summary,
            "--upload",
            f"{html_copy}:root",
            "--upload",
            f"{zip_path}:root",
        ]
        if local_sync.is_file():
            push_cmd.extend(["--upload", f"{local_sync}:root"])
        if args.phase:
            push_cmd.extend(["--phase", args.phase])
        if args.clear_blockers:
            push_cmd.append("--clear-blockers")
        if args.next:
            push_cmd.append("--replace-next")
            for nxt in args.next:
                push_cmd.extend(["--next", nxt])

        for draft_file in sorted(draft_dir.glob("*")):
            if draft_file.is_file():
                push_cmd.extend(["--upload", f"{draft_file}:draft"])

        for tool_path in (
            repo_dir / "scripts" / "build_site.py",
            repo_dir / "scripts" / "publish.py",
            repo_dir / "google-apps-script-sync.gs",
        ):
            if tool_path.is_file():
                push_cmd.extend(["--upload", f"{tool_path}:tools"])

        for done_item in args.done:
            push_cmd.extend(["--done", done_item])
        if args.dry_run:
            push_cmd.append("--dry-run")

        push_res = run_cmd(push_cmd, cwd=repo_dir, env={"AGY_ACCOUNT": args.account})
        print(push_res.stdout.strip())

        if not args.dry_run:
            status_res = run_cmd(
                [sys.executable, str(sync_script), "status", "--account", args.account],
                cwd=repo_dir,
                env={"AGY_ACCOUNT": args.account},
            )
            status_out = status_res.stdout.strip()
            print(status_out)
            if "STATUS: IN_SYNC" not in status_out:
                raise PublishError("Drive 同步後狀態非 IN_SYNC，請檢查上方輸出。")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="publish.py",
        description="2027 寒假澎湖慢旅網站｜一鍵驗證、發布 GitHub Pages 並同步 Google Drive",
    )
    parser.add_argument("--summary", help="同步至 Google Drive 的進度摘要（未加 --skip-drive 時必填）")
    parser.add_argument("--message", help="Git commit 訊息（預設同 --summary）")
    parser.add_argument("--phase", default="v1_verified_site_published", help="更新階段代號")
    parser.add_argument("--clear-blockers", action="store_true", help="清除現有卡點")
    parser.add_argument("--next", action="append", default=[], help="覆蓋更新待接續下一步（可重複）")
    parser.add_argument("--done", action="append", default=[], help="新增已完成里程碑（可重複）")
    parser.add_argument("--actor", default="antigravity", help="Drive 同步執行者名稱")
    parser.add_argument(
        "--account",
        default=os.environ.get("AGY_ACCOUNT") or DEFAULT_AGY_ACCOUNT,
        help=f"指定 gdrive 外掛帳號（預設：{DEFAULT_AGY_ACCOUNT}）",
    )
    parser.add_argument("--sync-script", help="本機 sync-progress.py 路徑")
    parser.add_argument("--skip-git", action="store_true", help="略過 git commit 與 push")
    parser.add_argument("--skip-pages", action="store_true", help="略過 GitHub Pages 上線輪詢檢查")
    parser.add_argument("--skip-drive", action="store_true", help="略過 Google Drive 打包與同步")
    parser.add_argument("--dry-run", action="store_true", help="執行驗證與預覽檢查，不寫入 Git 與 Drive")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if not args.skip_drive and not (args.summary and args.summary.strip()):
        parser.error("未設定 --skip-drive 時必須提供 --summary")

    repo_dir = Path(__file__).resolve().parent.parent
    commit_msg = (args.message or args.summary or "Update Penghu 2027 site").strip()

    try:
        verify_site(repo_dir)
        head_commit = (
            ""
            if args.skip_git
            else git_commit_and_push(repo_dir, commit_msg, args.dry_run)
        )
        if not args.skip_pages and not args.dry_run:
            verify_github_pages(head_commit)
        else:
            print("[3/4] 略過 GitHub Pages 輪詢驗證")

        if not args.skip_drive:
            sync_to_drive(repo_dir, args)
        else:
            print("[4/4] 略過 Google Drive 同步")
    except PublishError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print("\n全部流程完成！")
    return 0


if __name__ == "__main__":
    sys.exit(main())
