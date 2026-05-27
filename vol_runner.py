#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime

PLUGINS = [
    "windows.info",
    "windows.pslist",
    "windows.pstree",
    "windows.netscan",
    "windows.cmdline",
    "windows.dlllist",
    "windows.malfind",
]

def run_plugin(vol_bin, image, plugin, output_dir):
    print(f"[*] Running {plugin} ...")
    cmd = [vol_bin, "-f", image, plugin]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        output = result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        output = f"TIMEOUT: {plugin} exceeded 300 seconds."
    except Exception as e:
        output = f"ERROR: {e}"
    safe_name = plugin.replace(".", "_")
    with open(os.path.join(output_dir, f"{safe_name}.txt"), "w") as f:
        f.write(output)
    print(output[:500] if len(output) > 500 else output)
    return {"plugin": plugin, "output": output}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", "--file", required=True)
    parser.add_argument("--vol3", default="vol")
    parser.add_argument("-o", "--output", default="./vol_output")
    args = parser.parse_args()
    if not os.path.isfile(args.file):
        print(f"ERROR: File not found: {args.file}")
        sys.exit(1)
    os.makedirs(args.output, exist_ok=True)
    print(f"[*] Analysing: {args.file}")
    results = []
    for plugin in PLUGINS:
        results.append(run_plugin(args.vol3, args.file, plugin, args.output))
    with open(os.path.join(args.output, "results.json"), "w") as f:
        json.dump({"file": args.file, "timestamp": datetime.utcnow().isoformat(), "plugins": results}, f, indent=2)
    print(f"\n[+] Done. Results saved to {args.output}")

if __name__ == "__main__":
    main()
