import argparse, json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from .core import evaluate, load
from .workbench_import import import_csv

def runtime_root() -> Path:
    """Find demo and web assets in a checkout or a packaged install."""
    source_root = Path(__file__).resolve().parent.parent
    if (source_root / "web").is_dir():
        return source_root
    install_root = Path(sys.argv[0]).resolve().parent.parent / "share" / "sideeffectlab"
    if (install_root / "web").is_dir():
        return install_root
    raise FileNotFoundError("SideEffectLab web/demo assets are missing from this installation")

class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.startswith("/demo/"):
            return str(runtime_root() / path.lstrip("/"))
        return super().translate_path(path)

    def do_GET(self):
        if self.path == "/api":
            payload=json.dumps(evaluate(load(str(runtime_root() / "demo/replay.json")))).encode()
            self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(payload))); self.end_headers(); self.wfile.write(payload)
        else: super().do_GET()

def main():
    parser=argparse.ArgumentParser(prog="sideeffectlab")
    sub=parser.add_subparsers(dest="command",required=True)
    score=sub.add_parser("score",help="Score a local JSON replay"); score.add_argument("dataset",nargs="?",default="demo/replay.json")
    imp=sub.add_parser("import-workbench",help="Import local upstream item-level CSV.gz using separately frozen contracts")
    imp.add_argument("csv_gz"); imp.add_argument("--contracts",required=True); imp.add_argument("--model")
    serve=sub.add_parser("serve",help="Start local interactive UI"); serve.add_argument("--host",default="127.0.0.1"); serve.add_argument("--port",type=int,default=3000)
    args=parser.parse_args()
    if args.command=="score":
        dataset_path = Path(args.dataset)
        if not dataset_path.is_absolute() and not dataset_path.exists():
            dataset_path = runtime_root() / dataset_path
        print(json.dumps(evaluate(load(str(dataset_path))),indent=2))
    elif args.command=="import-workbench": print(json.dumps(import_csv(args.csv_gz,args.contracts,args.model),indent=2))
    else:
        import os; os.chdir(runtime_root() / "web")
        print(f"SideEffectLab at http://{args.host}:{args.port}")
        ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
if __name__=="__main__": main()
