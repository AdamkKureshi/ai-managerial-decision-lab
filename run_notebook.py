"""Execute the analysis in a fresh kernel and retain outputs only after success."""
import asyncio
import argparse
import copy
from pathlib import Path
import sys

import nbformat
from nbclient import NotebookClient

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare output without rewriting the notebook")
    args = parser.parse_args()
    # Build the first-run font cache outside the saved notebook outputs.
    from matplotlib import font_manager
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    root = Path(__file__).resolve().parent
    path = root / "notebooks" / "01_synthetic_experiment_analysis.ipynb"
    book = nbformat.read(path, as_version=4)
    baseline = copy.deepcopy(book)
    for cell in book.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    probe = nbformat.v4.new_code_cell("import sys; print(sys.prefix)")
    book.cells.insert(0, probe)
    NotebookClient(book, kernel_name="python3", timeout=600, record_timing=False).execute(cwd=str(root))
    prefix = book.cells.pop(0).outputs[0].text.strip()
    if Path(prefix).resolve() != Path(sys.prefix).resolve():
        raise RuntimeError("Notebook kernel is outside the active Python environment")
    for cell in book.cells:
        if cell.cell_type == "code" and cell.execution_count is not None:
            cell.execution_count -= 1
    nbformat.validate(book)
    if args.check:
        # Compare the same on-disk representation on both sides.
        book = nbformat.reads(nbformat.writes(book), as_version=4)
        for old, new in zip(baseline.cells, book.cells, strict=True):
            if old.get("outputs") != new.get("outputs"):
                for item in new.outputs:
                    print(item.output_type, item.get("text", "")[:300], list(item.get("data", {})))
                raise ValueError(f"Output changed in {new.id}")
        print("All saved outputs match the active kernel replay.")
        sys.exit(0)
    nbformat.write(book, path)
    print("Verified and saved", path, flush=True)
