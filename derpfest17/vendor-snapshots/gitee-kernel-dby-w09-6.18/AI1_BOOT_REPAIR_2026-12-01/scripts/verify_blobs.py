import base64
import hashlib
import json
import os
import subprocess
import sys

REPO = "hhdy/matepad11-dby-w09-agent-reports"
COMMIT = sys.argv[1]
BASE = "derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/AI1_BOOT_REPAIR_2026-12-01"
ROOT = "D:/workbuddy/2026-11-23-22-29-12/AI1_BOOT_REPAIR_2026-12-01"


def gh(*a):
    r = subprocess.run(["gh", "api"] + list(a), capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit("FAIL %s %s %s" % (a, r.stdout[:300], r.stderr[:300]))
    return r.stdout


def blob_sha(data):
    h = hashlib.sha1()
    h.update(b"blob %d\x00" % len(data))
    h.update(data)
    return h.hexdigest()


local = []
for d, _, fs in os.walk(ROOT):
    for f in fs:
        rel = os.path.relpath(os.path.join(d, f), ROOT).replace("\\", "/")
        local.append(rel)
local.sort()

head = json.loads(gh("repos/%s/git/commits/%s" % (REPO, COMMIT), "--jq", "{sha:.sha,tree:.tree.sha,parents:[.parents[].sha]}"))
tree_sha = head["tree"]
tree = json.loads(gh("repos/%s/git/trees/%s?recursive=1" % (REPO, tree_sha)))
remote = {}
for e in tree["tree"]:
    if e["type"] == "blob" and e["path"].startswith(BASE + "/"):
        remote[e["path"][len(BASE) + 1:]] = e["sha"]

print("commit   : %s" % head["sha"])
print("parents  : %s" % head["parents"])
print("tree     : %s" % tree_sha)
print("remote blobs under report dir: %d ; local files: %d" % (len(remote), len(local)))
print()
print("%-36s %10s %-41s %s" % ("PATH", "BYTES", "GIT BLOB SHA1", "RESULT"))

match = bad = 0
for rel in local:
    data = open(os.path.join(ROOT, rel), "rb").read()
    mine = blob_sha(data)
    theirs = remote.get(rel)
    ok = mine == theirs
    match += ok
    bad += (not ok)
    print("%-36s %10d %-41s %s" % (rel, len(data), mine, "MATCH" if ok else "MISMATCH remote=%s" % theirs))

extra = sorted(set(remote) - set(local))
missing = sorted(set(local) - set(remote))
print()
print("extra on remote : %s" % (extra or "NONE"))
print("missing on remote: %s" % (missing or "NONE"))
print()
print("SUMMARY: match=%d mismatch=%d extra=%d missing=%d" % (match, bad, len(extra), len(missing)))

# independent second pass: decode the stored blob for every file and compare raw bytes
print()
print("--- second pass: decode each stored blob and diff raw bytes ---")
ok2 = 0
for rel in local:
    theirs = remote.get(rel)
    if not theirs:
        continue
    content = gh("repos/%s/git/blobs/%s" % (REPO, theirs), "--jq", ".content").replace("\n", "")
    stored = base64.b64decode(content)
    disk = open(os.path.join(ROOT, rel), "rb").read()
    if stored == disk:
        ok2 += 1
    else:
        print("  DIFF %s stored=%d disk=%d" % (rel, len(stored), len(disk)))
print("  raw-byte identical: %d / %d" % (ok2, len(local)))
