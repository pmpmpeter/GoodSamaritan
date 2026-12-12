"""Builds video_catalog.json (every video in the repo, on main and jamp-reels) and fails if any two
videos are the same file or share the same opening line. Run before adding a new batch:
    python3 tools/check_duplicates.py"""
import json, subprocess, sys, re

def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout

def show_json(ref, path):
    try: return json.loads(git("show", f"{ref}:{path}"))
    except subprocess.CalledProcessError: return []

videos = {}  # path -> blob sha (same sha = byte-identical file)
for ref in ("origin/main", "HEAD"):
    for line in git("ls-tree", "-r", ref).splitlines():
        meta, path = line.split("\t", 1)
        if path.endswith(".mp4"): videos[path] = meta.split()[2]
for line in git("ls-files", "--others", "--exclude-standard", "*.mp4").splitlines():
    videos[line] = git("hash-object", line).strip()

topics = {}  # path -> opening line
for e in show_json("origin/main", "posting_plan.json"): topics[e["file"]] = e["caption"].split("\n")[0]
for e in show_json("HEAD", "jamp/posting_plan.json"): topics[e["file"]] = e["description"].split("\n")[0]
for e in json.load(open("batch2/posting_plan.json")): topics[e["file"]] = e["description"].split("\n")[0]

catalog = [dict(file=p, sha=s, opening_line=topics.get(p, "")) for p, s in sorted(videos.items())]
json.dump(catalog, open("video_catalog.json", "w"), indent=1, ensure_ascii=False)

def norm(t): return re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()
problems = []
seen = {}
for c in catalog:
    if c["sha"] in seen: problems.append(f"same file: {c['file']} == {seen[c['sha']]}")
    seen.setdefault(c["sha"], c["file"])
seen = {}
for c in catalog:
    k = norm(c["opening_line"])
    if not k: continue
    if k in seen: problems.append(f"same opening line: {c['file']} and {seen[k]}: {c['opening_line']}")
    seen.setdefault(k, c["file"])
print(f"{len(catalog)} videos catalogued, {len(problems)} duplicate(s)")
for p in problems: print("  " + p)
sys.exit(1 if problems else 0)
