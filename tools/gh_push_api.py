"""Push a local directory to a GitHub repo through the REST Git Data API (for machines where github.com:443 git is blocked but api.github.com works).
Usage: python gh_push_api.py <repo owner/name> <local dir> <branch> <commit message>"""
import sys, os, base64, json, subprocess
repo, root, branch, msg = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
def api(*args, input_bytes=None):
    r = subprocess.run(["gh", "api", *args], input=input_bytes, capture_output=True)
    if r.returncode != 0:
        raise SystemExit("gh api failed: %s %s" % (args[:2], r.stderr.decode(errors="replace")[:400]))
    return json.loads(r.stdout.decode()) if r.stdout.strip() else {}
entries = []
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d not in (".git",)]
    for f in fn:
        full = os.path.join(dp, f)
        rel = os.path.relpath(full, root).replace(os.sep, "/")
        data = open(full, "rb").read()
        b = api("-X", "POST", "repos/%s/git/blobs" % repo, "--input", "-",
                input_bytes=json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}).encode())
        entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": b["sha"]})
        print("blob", rel, len(data))
tree = api("-X", "POST", "repos/%s/git/trees" % repo, "--input", "-", input_bytes=json.dumps({"tree": entries}).encode())
# parent (if branch exists)
parent = None
r = subprocess.run(["gh", "api", "repos/%s/git/ref/heads/%s" % (repo, branch)], capture_output=True)
if r.returncode == 0:
    parent = json.loads(r.stdout.decode())["object"]["sha"]
commit_payload = {"message": msg, "tree": tree["sha"], "parents": [parent] if parent else []}
c = api("-X", "POST", "repos/%s/git/commits" % repo, "--input", "-", input_bytes=json.dumps(commit_payload).encode())
if parent:
    api("-X", "PATCH", "repos/%s/git/refs/heads/%s" % (repo, branch), "--input", "-", input_bytes=json.dumps({"sha": c["sha"]}).encode())
else:
    api("-X", "POST", "repos/%s/git/refs" % repo, "--input", "-", input_bytes=json.dumps({"ref": "refs/heads/%s" % branch, "sha": c["sha"]}).encode())
print("pushed commit", c["sha"], "to", repo, branch)
