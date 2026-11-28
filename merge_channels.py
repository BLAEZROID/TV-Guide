#!/usr/bin/env python3
"""Merge several iptv-org/epg channels.xml files into one, dropping duplicate xmltv_ids.
Usage: python3 merge_channels.py out.xml in1.xml in2.xml ..."""
import re, sys
out, ins = sys.argv[1], sys.argv[2:]
seen, lines = set(), []
for path in ins:
    for line in re.findall(r'<channel\b[^>]*>.*?</channel>', open(path, encoding="utf-8").read(), re.S):
        x = re.search(r'xmltv_id="([^"]+)"', line).group(1)
        if x not in seen:
            seen.add(x); lines.append("  " + line)
open(out, "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<channels>\n' + "\n".join(lines) + "\n</channels>\n")
print(f"merged {len(lines)} channels from {len(ins)} files")
