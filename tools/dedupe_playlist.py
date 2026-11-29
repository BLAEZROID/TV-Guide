#!/usr/bin/env python3
"""Remove duplicate feeds of the same channel from a playlist, keeping the best one.

Usage: python3 tools/dedupe_playlist.py in.m3u out.m3u guide.xml(.gz) [results.tsv]

Channels count as duplicates when their tvg-id is the same before the "@" (CNN.us@SD / CNN.us@HD,
Fox.us@KDFW / Fox.us@WNYW ...). The kept feed is chosen in this order:
  1. works without a VPN (from results.tsv, a stream test; optional)
  2. has listings in the guide
  3. no "[US VPN]" tag, not a West-coast copy
  4. higher resolution
  5. earlier in the playlist (the playlist is already sorted most-popular first)
Malayalam groups get a "Malayalam - " prefix so they sit together in players."""
import gzip, re, sys

src, out, guide = sys.argv[1:4]
results = sys.argv[4] if len(sys.argv) > 4 else None

opener = gzip.open if guide.endswith(".gz") else open
with opener(guide, "rt", encoding="utf-8") as f:
    has_epg = set(re.findall(r'<programme [^>]*channel="([^"]+)"', f.read()))

ok_urls = None
if results:
    ok_urls = {l.split("\t")[1] for l in open(results) if l.startswith("OK")}

lines = open(src, encoding="utf-8").read().split("\n")
header = [l for l in lines[:3] if l.startswith("#EXTM3U") or l.startswith("#PLAYLIST")]
entries, i = [], 0
while i < len(lines):
    if lines[i].startswith("#EXTINF"):
        j = i + 1
        while j < len(lines) and lines[j].startswith("#"):
            j += 1
        ext = lines[i]
        tid = re.search(r'tvg-id="([^"]*)"', ext).group(1)
        name = ext.rsplit(",", 1)[1]
        res = re.search(r"\((\d+)[pi]\)", name)
        entries.append(dict(ext=ext, opts=lines[i + 1:j], url=lines[j].strip(), tid=tid, base=tid.split("@")[0],
                            name=name, res=int(res.group(1)) if res else 0, pos=len(entries)))
        i = j + 1
    else:
        i += 1

def rank(e):
    return (0 if ok_urls is None or e["url"] in ok_urls else 1,
            0 if e["tid"] in has_epg else 1,
            1 if "[US VPN]" in e["name"] else 0,
            1 if re.search(r"\bWest\b", e["name"]) else 0,
            -e["res"], e["pos"])

best = {}
for e in entries:
    if e["base"] not in best or rank(e) < rank(best[e["base"]]):
        best[e["base"]] = e
keep = sorted(best.values(), key=lambda e: e["pos"])
dropped = [e for e in entries if best[e["base"]] is not e]

def regroup(ext):
    m = re.search(r'group-title="([^"]*)"', ext)
    g = m.group(1) if m else "Undefined"
    if not g.startswith("US ") and not g.startswith("Malayalam"):
        g = "Malayalam - " + g.split(";")[0]
    return re.sub(r'group-title="[^"]*"', f'group-title="{g}"', ext)

with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(header) + "\n")
    for e in keep:
        f.write("\n".join([regroup(e["ext"])] + e["opts"] + [e["url"]]) + "\n")

print(f"kept {len(keep)} of {len(entries)} channels; {sum(e['tid'] in has_epg for e in keep)} have guide listings")
for base in dict.fromkeys(e["base"] for e in dropped):
    print(f"  {best[base]['name']}  <- kept;  removed: " + "; ".join(e["name"] for e in dropped if e["base"] == base))
