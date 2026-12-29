"""Dựng notebook từ các ô `# %%` bằng kernel Python cục bộ.

Chạy từ thư mục đồ án:
    python phan-tich/dung_notebook.py 01-lam-sach
"""

import argparse
import asyncio
import json
import os
import re
import sys
import tempfile
from pathlib import Path

from jupyter_client import AsyncKernelManager


PHAN_TICH = Path(__file__).resolve().parent
MOC_O = re.compile(r"^# %%(?:[ \t]+(\[markdown\]))?[ \t]*$")
MAU_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def doc_o(path):
    """Đọc nguồn dạng percent, giữ nguyên xuống dòng của code và Markdown."""
    loai, dong_o = "code", []
    for dong in path.read_text(encoding="utf-8-sig").splitlines():
        moc = MOC_O.fullmatch(dong)
        if moc:
            if any(d.strip() for d in dong_o):
                yield loai, "\n".join(dong_o).strip("\n")
            loai = "markdown" if moc[1] else "code"
            dong_o = []
        else:
            if loai == "markdown":
                if dong and dong != "#" and not dong.startswith("# "):
                    raise ValueError(f"Dòng Markdown phải bắt đầu bằng '# ': {dong}")
                dong = dong.removeprefix("# ") if dong != "#" else ""
            dong_o.append(dong)
    if any(d.strip() for d in dong_o):
        yield loai, "\n".join(dong_o).strip("\n")


async def chay_o(client, nguon, an=False):
    msg_id = client.execute(nguon, silent=an, allow_stdin=False)
    outputs = []
    while True:
        msg = await client.get_iopub_msg(timeout=120)
        if msg["parent_header"].get("msg_id") != msg_id:
            continue
        loai, noi_dung = msg["msg_type"], msg["content"]
        if loai == "status" and noi_dung["execution_state"] == "idle":
            break
        if loai == "stream":
            if (outputs and outputs[-1]["output_type"] == "stream"
                    and outputs[-1]["name"] == noi_dung["name"]):
                outputs[-1]["text"] += noi_dung["text"]
            else:
                outputs.append({"output_type": loai, "name": noi_dung["name"], "text": noi_dung["text"]})
        elif loai in ("display_data", "execute_result"):
            output = {"output_type": loai, "data": noi_dung["data"], "metadata": noi_dung["metadata"]}
            if loai == "execute_result":
                output["execution_count"] = noi_dung["execution_count"]
            outputs.append(output)

    while True:
        tra_loi = await client.get_shell_msg(timeout=120)
        if tra_loi["parent_header"].get("msg_id") == msg_id:
            return tra_loi["content"], outputs


async def dung_notebook(ten):
    nguon = list(doc_o(PHAN_TICH / f"{ten}.py"))
    cells = []
    with tempfile.TemporaryDirectory(prefix="dung-notebook-", dir=PHAN_TICH) as thu_muc_tam:
        runtime = Path(thu_muc_tam)
        kernel = AsyncKernelManager(kernel_name="python3", ip="127.0.0.1",
                                    connection_file=str(runtime / "kernel.json"))
        client = None
        await kernel.start_kernel(
            cwd=PHAN_TICH,
            env={**os.environ, "IPYTHONDIR": str(runtime / "ipython"), "PYTHONDONTWRITEBYTECODE": "1"},
            extra_arguments=["--HistoryManager.enabled=False", "--IPKernelApp.log_level=ERROR"],
        )
        try:
            client = kernel.client()
            client.start_channels()
            await client.wait_for_ready(timeout=60)
            tra_loi, _ = await chay_o(client, "%matplotlib inline", an=True)
            if tra_loi["status"] != "ok":
                in_loi("Khởi tạo matplotlib", tra_loi)
                return 1

            for i, (loai, noi_dung) in enumerate(nguon, start=1):
                cell = {"cell_type": loai, "metadata": {}, "source": noi_dung.splitlines(keepends=True)}
                if loai == "code":
                    tra_loi, outputs = await chay_o(client, noi_dung)
                    if tra_loi["status"] != "ok":
                        in_loi(f"Ô {i}", tra_loi)
                        return 1
                    cell.update(execution_count=tra_loi["execution_count"], outputs=outputs)
                cells.append(cell)
        finally:
            if client is not None:
                client.stop_channels()
            await kernel.shutdown_kernel(now=True)

    for i, cell in enumerate(cells, start=1):
        cell["id"] = f"cell-{i:03d}"
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "file_extension": ".py", "mimetype": "text/x-python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    dich = PHAN_TICH / f"{ten}.ipynb"
    dich.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Đã ghi {dich}")
    return 0


def in_loi(noi, tra_loi):
    chi_tiet = "\n".join(tra_loi.get("traceback", [])) or tra_loi["status"]
    print(f"{noi}\n{MAU_ANSI.sub('', chi_tiet)}", file=sys.stderr)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ten", help="Tên notebook, ví dụ 01-lam-sach")
    ten = parser.parse_args().ten
    if Path(ten).name != ten or ten in {".", ".."}:
        parser.error("Chỉ truyền tên notebook, ví dụ 01-lam-sach")
    return asyncio.run(dung_notebook(ten), loop_factory=asyncio.SelectorEventLoop)


if __name__ == "__main__":
    sys.exit(main())
