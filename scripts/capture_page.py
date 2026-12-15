"""Capture a live page with curl (R30), stamped with UTC time and sha256, into
data/source_documents/<dir>/. Prints status, bytes, sha256, path. Never overwrites.
Usage: python scripts/capture_page.py <dir> <name> <url>
The edition/DECLARED entry in scripts/check_source_editions.py is added by hand after reading."""
import datetime, hashlib, os, subprocess, sys
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
d, name, url = sys.argv[1:4]
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
ext = '.pdf' if url.lower().split('?')[0].endswith('.pdf') else '.html'
out = os.path.join('data', 'source_documents', d, f'{name}_{stamp}{ext}')
os.makedirs(os.path.dirname(out), exist_ok=True)
r = subprocess.run(['curl', '-sL', '-A', UA, '-o', out, '--max-time', '60', '-w', '%{http_code} %{size_download}', url], capture_output=True, text=True)
sha = hashlib.sha256(open(out, 'rb').read()).hexdigest() if os.path.exists(out) else '-'
print(r.stdout.strip(), sha[:16], out)
