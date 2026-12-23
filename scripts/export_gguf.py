"""Merge the adapter into the base model and make one small file that llama.cpp or Ollama can serve.

    python scripts/export_gguf.py --llama-cpp ../llama.cpp      # writes merged/hinglish-support-q8.gguf
    llama-server -m merged/hinglish-support-q8.gguf --jinja     # OpenAI-compatible API on port 8080
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hindesk.model import ADAPTER, BASE, load  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--adapter", default=str(ADAPTER))
    ap.add_argument("--llama-cpp", required=True, help="a llama.cpp checkout with llama-quantize built in build/bin")
    ap.add_argument("--type", default="q8_0")
    a = ap.parse_args()
    out, cpp = ROOT / "merged", Path(a.llama_cpp)
    model, tok = load(a.adapter, a.base)
    model.merge_and_unload().save_pretrained(out / "hf")
    tok.save_pretrained(out / "hf")
    env = {**os.environ, "PYTHONPATH": str(cpp / "gguf-py")}
    full, small = out / "hinglish-support-bf16.gguf", out / f"hinglish-support-{a.type.split('_')[0]}.gguf"
    subprocess.run([sys.executable, cpp / "convert_hf_to_gguf.py", out / "hf", "--outtype", "bf16", "--outfile", full], check=True, env=env)
    subprocess.run([cpp / "build/bin/llama-quantize", full, small, a.type], check=True)
    print(small, f"{small.stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
