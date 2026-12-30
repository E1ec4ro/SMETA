import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def _run(cmd: list[str], timeout_sec: float) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_sec)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "Неизвестная ошибка конвертера").strip()
        raise RuntimeError(err)


def convert_dwg_to_dxf(input_path: str | Path, output_path: str | Path) -> Path:
    """
    Конвертирует DWG -> DXF.

    Поддерживаемые варианты запуска:
    1) DEMO_DWG2DXF_CMD_TEMPLATE, например:
       dwg2dxf "{input}" "{output}"
    2) ODA File Converter (CLI).
    """
    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not input_path.is_file():
        raise FileNotFoundError(f"Входной файл не найден: {input_path}")

    timeout_sec = float(os.getenv("DEMO_ODA_TIMEOUT_SECONDS", "30"))
    template = os.getenv("DEMO_DWG2DXF_CMD_TEMPLATE", "").strip()
    if template:
        cmd_str = template.format(input=str(input_path), output=str(output_path))
        _run(cmd_str.split(), timeout_sec)
        if not output_path.is_file():
            raise RuntimeError("Конвертер завершился без формирования DXF-файла.")
        return output_path

    oda_bin = os.getenv("DEMO_ODA_CONVERTER_BIN", "ODAFileConverter")
    if shutil.which(oda_bin) is None:
        raise RuntimeError(
            "Не найден ODA File Converter. Установите ODA CLI или задайте DEMO_DWG2DXF_CMD_TEMPLATE."
        )

    with tempfile.TemporaryDirectory() as in_dir, tempfile.TemporaryDirectory() as out_dir:
        in_root = Path(in_dir)
        out_root = Path(out_dir)
        src = in_root / input_path.name
        src.write_bytes(input_path.read_bytes())

        out_ver = os.getenv("DEMO_ODA_OUTPUT_VERSION", "ACAD2018")
        cmd = [
            oda_bin,
            str(in_root),
            str(out_root),
            out_ver,
            "DXF",
            "0",
            "1",
            input_path.name,
        ]
        _run(cmd, timeout_sec)
        produced = out_root / f"{input_path.stem}.dxf"
        if not produced.is_file():
            raise RuntimeError("ODA Converter не сформировал DXF-файл.")
        output_path.write_bytes(produced.read_bytes())
    return output_path

