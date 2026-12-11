import json, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

path = Path("port-sizes.json")
old = json.loads(path.read_text()) if path.exists() else {}
catalog = json.loads(Path("ports.json").read_text(encoding="utf-8-sig"))
urls = sorted({v if isinstance(v,str) else v["url"] for v in catalog.values()})

def measure(url):
    result = subprocess.run(["curl","-fsSIL","--proto","=https","--max-time","15",
        "--retry","1","--",url.replace(" ","%20")],capture_output=True)
    if not result.returncode:
        headers = result.stdout.replace(b"\r",b"").strip().split(b"\n\n")[-1]
        for line in headers.splitlines():
            key,_,value = line.partition(b":")
            if key.lower()==b"content-length" and value.strip().isdigit() and int(value)>0:
                return int(value)
    print("::warning::Size unavailable for",url)
    return old.get(url)

with ThreadPoolExecutor(4) as pool:
    sizes = {u:n for u,n in zip(urls,pool.map(measure,urls)) if n}
if not sizes:
    raise SystemExit("No sizes available")
path.write_text(json.dumps(sizes,indent=2)+"\n")
print(len(sizes), "of",len(urls))
