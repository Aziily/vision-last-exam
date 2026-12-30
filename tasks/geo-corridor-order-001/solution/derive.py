from pathlib import Path
import csv,json
rows=list(csv.DictReader(Path(__file__).with_name('windows.csv').open()))
rows.sort(key=lambda r:int(r['local_start_frame']),reverse=True)
assert all(int(a['local_start_frame'])>=int(b['local_end_exclusive']) for a,b in zip(rows,rows[1:]))
print(json.dumps({'order':[r['clip'] for r in rows]}))
