"""Execute every notebook in-place so outputs are embedded."""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Windows fix: zmq on Python 3.14 requires the selector event loop.
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"


def main() -> None:
    for p in sorted(NB_DIR.glob("*.ipynb")):
        print(f"executing {p.name} ...", file=sys.stderr)
        nb = nbformat.read(p, as_version=4)
        client = NotebookClient(
            nb,
            timeout=600,
            kernel_name="python3",
            resources={"metadata": {"path": str(ROOT)}},
        )
        client.execute()
        nbformat.write(nb, p)
    print("all notebooks executed.", file=sys.stderr)


if __name__ == "__main__":
    main()
