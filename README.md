# TV-Guide

One EPG for both playlists, refreshed every 6 hours by a GitHub Action using [iptv-org/epg](https://github.com/iptv-org/epg):

https://blaezroid.github.io/TV-Guide/guide.xml.gz

Combined playlist (English + Malayalam, duplicates removed), using this guide:

https://blaezroid.github.io/TV-Guide/english-malayalam.m3u

It merges the channel lists from [English-TV](https://github.com/BLAEZROID/English-TV) and
[Malayalam-TV](https://github.com/BLAEZROID/Malayalam-TV), so editing either `channels.xml` is picked up on the next run.
