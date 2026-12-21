import collections
from pystac_client import Client
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
BB = [107.65, -6.65, 107.95, -6.35]
for kol in ("sentinel-1-rtc",):
    its = list(cat.search(collections=[kol], bbox=BB, datetime="2025-06-01/2026-12-31").items())
    c = collections.Counter(i.properties["datetime"][:7] for i in its)
    print(kol, "item:", len(its), "terakhir:", max(i.properties["datetime"] for i in its)[:10])
    print(sorted(c.items()))
    plat = collections.Counter(i.properties.get("platform") for i in its)
    print(plat)
