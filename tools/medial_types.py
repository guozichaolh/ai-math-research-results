"""Run medial_test.py on every pointed cycle type of order n (all partitions with a distinguished part),
sequentially, each with a hard timeout; results appended to E:/oma/jobs/medial_<n>.txt (finished types are skipped).
Usage: python medial_types.py <n> <timeout_per_type> <solver>
"""
import sys, os, subprocess, time
n = int(sys.argv[1]); timo = int(sys.argv[2]); name = sys.argv[3]
OUT = "E:/oma/jobs/medial_%d.txt" % n
def parts(m, mx):
    if m == 0: yield []; return
    for p in range(min(m, mx), 0, -1):
        for rest in parts(m - p, p): yield [p] + rest
done = set()
if os.path.exists(OUT):
    done = set(l.split()[1] + "|" + l.split()[2] for l in open(OUT) if len(l.split()) >= 3)
types = []
for k in range(1, n + 1):
    for p in parts(n - k, n - k):
        types.append((k, p))
print("MEDIAL TYPES n=%d: %d pointed types, %d already done" % (n, len(types), len(done)), flush=True)
nsat = 0
for k, p in types:
    key = "k%d|%s" % (k, "-".join(map(str, p)) if p else "full")
    if key in done:
        continue
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", "-u", "E:/oma/scratch/medial_test.py", str(n), str(k),
                            ",".join(map(str, p)), name], capture_output=True, text=True, timeout=timo)
        out = [l for l in r.stdout.splitlines() if l.startswith("RESULT") or l.startswith("!!!!") or "VERIFY" in l]
        res = " | ".join(out)[:200] if out else "NO-OUTPUT rc=%d %s" % (r.returncode, r.stderr[-200:])
    except subprocess.TimeoutExpired:
        res = "TIMEOUT after %ds" % timo
    if "SAT in" in res and "UNSAT" not in res.split("SAT in")[0][-3:]:
        nsat += 1
    with open(OUT, "a") as f:
        f.write("%s %s %s\n" % (time.strftime("%H:%M:%S"), key, res)); f.flush(); os.fsync(f.fileno())
    print("%s %s: %s (%.0fs)" % (time.strftime("%H:%M:%S"), key, res[:120], time.time() - t0), flush=True)
    if "!!!!" in res:
        print("STOP: non-medial model found", flush=True); break
print("MEDIAL TYPES DONE n=%d" % n, flush=True)
