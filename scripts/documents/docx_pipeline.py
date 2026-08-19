#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build editable DOCX, export the same document to PDF, and verify the chain."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


SCRIPT_DIR = Path(__file__).resolve().parent
WORD_SCRIPT = SCRIPT_DIR / "word_export.ps1"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_executable(name: str, candidates: tuple[Path, ...] = ()) -> str | None:
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which(name)


def pandoc_path() -> str | None:
    configured = os.environ.get("MATH_MODELING_PANDOC")
    registry_candidate: Path | None = None
    if not configured and os.name == "nt":
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
                configured = winreg.QueryValueEx(key, "MATH_MODELING_PANDOC")[0]
        except (FileNotFoundError, OSError):
            configured = None
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            for access in (winreg.KEY_READ, winreg.KEY_READ | winreg.KEY_WOW64_32KEY, winreg.KEY_READ | winreg.KEY_WOW64_64KEY):
                try:
                    with winreg.OpenKey(hive, r"Software\Microsoft\Windows\CurrentVersion\Uninstall", 0, access) as root:
                        for index in range(winreg.QueryInfoKey(root)[0]):
                            try:
                                with winreg.OpenKey(root, winreg.EnumKey(root, index)) as item:
                                    name = str(winreg.QueryValueEx(item, "DisplayName")[0])
                                    if name.lower().startswith("pandoc"):
                                        location = str(winreg.QueryValueEx(item, "InstallLocation")[0])
                                        registry_candidate = Path(location) / "pandoc.exe"
                                        break
                            except (FileNotFoundError, OSError):
                                continue
                except (FileNotFoundError, OSError):
                    continue
                if registry_candidate:
                    break
            if registry_candidate:
                break
    return find_executable(
        "pandoc",
        tuple(
            path
            for path in (
                Path(configured) if configured else None,
                registry_candidate,
                Path(os.environ.get("LOCALAPPDATA", "")) / "Pandoc" / "pandoc.exe",
                Path(os.environ.get("PROGRAMFILES", "")) / "Pandoc" / "pandoc.exe",
            )
            if path is not None
        ),
    )


def powershell_path() -> str | None:
    return find_executable("powershell.exe") or find_executable("pwsh.exe")


def word_available() -> bool:
    shell = powershell_path()
    if not shell:
        return False
    command = "[bool]([type]::GetTypeFromProgID('Word.Application'))"
    proc = subprocess.run([shell, "-NoProfile", "-Command", command], capture_output=True, text=True)
    return proc.returncode == 0 and "True" in proc.stdout


def run_word(mode: str, source: Path, output: Path) -> None:
    shell = powershell_path()
    if not shell or not word_available():
        raise RuntimeError("Microsoft Word COM 不可用")
    proc = subprocess.run(
        [
            shell,
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(WORD_SCRIPT),
            "-Mode",
            mode,
            "-InputPath",
            str(source),
            "-OutputPath",
            str(output),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0 or not output.is_file():
        raise RuntimeError(proc.stdout.strip() or f"Word {mode} 失败")


def docx_stats(path: Path) -> tuple[dict, str]:
    if not zipfile.is_zipfile(path):
        raise ValueError("不是有效 DOCX OOXML 包")
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        if "word/document.xml" not in names:
            raise ValueError("DOCX 缺少 word/document.xml")
        root = ET.fromstring(archive.read("word/document.xml"))
        texts = [node.text or "" for node in root.iter(f"{{{W_NS}}}t")]
        paragraphs = sum(1 for _ in root.iter(f"{{{W_NS}}}p"))
        tables = sum(1 for _ in root.iter(f"{{{W_NS}}}tbl"))
        equations = sum(1 for _ in root.iter(f"{{{M_NS}}}oMath")) + sum(1 for _ in root.iter(f"{{{M_NS}}}oMathPara"))
        media = len([name for name in names if name.startswith("word/media/") and not name.endswith("/")])
    visible = "".join(texts)
    return {
        "sha256": sha256(path),
        "size": path.stat().st_size,
        "editable_paragraphs": paragraphs,
        "native_tables": tables,
        "native_equation_nodes": equations,
        "media_files": media,
        "text_chars": len(visible),
    }, visible


def pdf_info(path: Path) -> tuple[dict, str]:
    if not path.is_file() or path.stat().st_size < 100:
        raise ValueError("PDF 文件无效")
    with path.open("rb") as handle:
        signature = handle.read(4)
    if signature != b"%PDF":
        raise ValueError("PDF 文件无效")
    pages: int | None = None
    text = ""
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        pages = len(reader.pages)
        text = "".join((page.extract_text() or "") for page in reader.pages)
    except Exception:
        pdfinfo = find_executable("pdfinfo")
        if pdfinfo:
            proc = subprocess.run([pdfinfo, str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
            match = re.search(r"(?mi)^Pages:\s*(\d+)", proc.stdout)
            pages = int(match.group(1)) if match else None
    return {"sha256": sha256(path), "size": path.stat().st_size, "page_count": pages, "text_chars": len(text)}, text


def normalized(text: str) -> str:
    return re.sub(r"\s+", "", text).lower()


def chain_path(docx: Path) -> Path:
    project = docx.parent.parent if docx.parent.name == "论文" else docx.parent
    return project / "检查结果" / "dual_output_chain.json"


def default_report_path(docx: Path) -> Path:
    project = docx.parent.parent if docx.parent.name == "论文" else docx.parent
    return project / "检查结果" / "dual_output_report.json"


def verify(docx: Path, pdf: Path, output: Path, visual_qa: Path | None = None) -> dict:
    errors: list[str] = []
    try:
        docx_data, docx_text = docx_stats(docx)
    except Exception as exc:
        docx_data, docx_text = {}, ""
        errors.append(str(exc))
    try:
        pdf_data, pdf_text = pdf_info(pdf)
    except Exception as exc:
        pdf_data, pdf_text = {}, ""
        errors.append(str(exc))
    chain_file = chain_path(docx)
    chain = {}
    if chain_file.exists():
        try:
            chain = json.loads(chain_file.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"双格式生成链无法解析: {exc}")
    else:
        errors.append("缺少 dual_output_chain.json，无法证明 PDF 来自当前 DOCX")
    same_source = bool(
        docx_data
        and pdf_data
        and chain.get("docx_sha256") == docx_data.get("sha256")
        and chain.get("pdf_sha256") == pdf_data.get("sha256")
    )
    if not same_source:
        errors.append("DOCX/PDF 哈希与同源生成链不一致")
    if docx_data.get("editable_paragraphs", 0) < 1:
        errors.append("DOCX 没有可编辑段落")
    if chain.get("source_math_expected") and docx_data.get("native_equation_nodes", 0) < 1:
        errors.append("源文档包含数学公式，但 DOCX 未检测到 Word 原生公式节点")
    similarity = None
    a, b = normalized(docx_text), normalized(pdf_text)
    if a and b:
        similarity = round(difflib.SequenceMatcher(None, a, b).ratio(), 4)
        if similarity < 0.65:
            errors.append(f"DOCX/PDF 可提取文本相似度过低: {similarity}")
    visual = {"all_pages_reviewed": False, "defects": ["尚未提供全页视觉检查记录"]}
    if visual_qa and visual_qa.exists():
        visual = json.loads(visual_qa.read_text(encoding="utf-8"))
    if visual.get("all_pages_reviewed") is not True:
        errors.append("尚未完成 PDF 全页视觉检查")
    reviewed_pages = visual.get("reviewed_pages")
    page_count = pdf_data.get("page_count")
    if isinstance(page_count, int) and page_count > 0:
        expected_pages = set(range(1, page_count + 1))
        actual_pages = set(reviewed_pages) if isinstance(reviewed_pages, list) else set()
        if actual_pages != expected_pages:
            errors.append(f"视觉检查页码不完整，应覆盖 1 至 {page_count} 页")
    if visual.get("defects"):
        errors.append("PDF 视觉检查仍有缺陷")
    report = {
        "ok": not errors,
        "same_source": same_source,
        "docx": docx_data,
        "pdf": pdf_data,
        "text_similarity": similarity,
        "visual_qa": visual,
        "errors": errors,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def render_pdf(pdf: Path, output_dir: Path) -> list[Path]:
    renderer = find_executable(
        "pdftoppm",
        (
            Path.home() / ".cache" / "codex-runtimes" / "codex-primary-runtime" / "dependencies" / "native" / "poppler" / "Library" / "bin" / "pdftoppm.exe",
            Path.home() / ".cache" / "codex-runtimes" / "codex-primary-runtime" / "dependencies" / "bin" / "override" / "pdftoppm.exe",
            Path.home() / ".cache" / "codex-runtimes" / "codex-primary-runtime" / "dependencies" / "bin" / "override" / "pdftoppm.cmd",
        ),
    )
    if not renderer:
        raise RuntimeError("缺少 pdftoppm，无法渲染 PDF")
    output_dir.mkdir(parents=True, exist_ok=True)
    prefix = output_dir / "page"
    proc = subprocess.run([renderer, "-png", "-r", "150", str(pdf), str(prefix)], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr or proc.stdout or "PDF 渲染失败")
    return sorted(output_dir.glob("page-*.png"))


def command_probe(_: argparse.Namespace) -> int:
    data = {"pandoc": pandoc_path(), "powershell": powershell_path(), "word_com": word_available(), "pdftoppm": find_executable("pdftoppm")}
    data["ok"] = bool(data["pandoc"] and data["word_com"])
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data["ok"] else 1


def command_convert(args: argparse.Namespace) -> int:
    source, output = Path(args.input).resolve(), Path(args.output).resolve()
    if not source.is_file():
        raise SystemExit(f"模板不存在: {source}")
    run_word("convert-template", source, output)
    print(output)
    return 0


def command_build(args: argparse.Namespace) -> int:
    source = Path(args.source).resolve()
    docx = Path(args.docx).resolve()
    pdf = Path(args.pdf).resolve()
    reference = Path(args.reference_doc).resolve() if args.reference_doc else None
    pandoc = pandoc_path()
    if not pandoc:
        raise SystemExit("缺少 Pandoc")
    if not source.is_file():
        raise SystemExit(f"内容源不存在: {source}")
    docx.parent.mkdir(parents=True, exist_ok=True)
    command = [pandoc, str(source), "--from", "markdown+tex_math_dollars", "--to", "docx", "--output", str(docx)]
    if reference:
        if not reference.is_file():
            raise SystemExit(f"Word 模板不存在: {reference}")
        command.extend(["--reference-doc", str(reference)])
    proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0 or not docx.is_file():
        raise SystemExit(proc.stdout or "Pandoc 生成 DOCX 失败")
    run_word("export-pdf", docx, pdf)
    chain = {
        "source": str(source),
        "source_sha256": sha256(source),
        "source_math_expected": bool(re.search(r"(?<!\\)\$[^$]+(?<!\\)\$|\\\[|\\begin\{equation", source.read_text(encoding="utf-8", errors="replace"))),
        "docx_sha256": sha256(docx),
        "pdf_sha256": sha256(pdf),
        "renderer": "Microsoft Word",
        "pandoc": pandoc,
    }
    chain_file = chain_path(docx)
    chain_file.parent.mkdir(parents=True, exist_ok=True)
    chain_file.write_text(json.dumps(chain, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "docx": str(docx), "pdf": str(pdf), "chain": str(chain_file)}, ensure_ascii=False, indent=2))
    return 0


def command_render(args: argparse.Namespace) -> int:
    pages = render_pdf(Path(args.pdf).resolve(), Path(args.output_dir).resolve())
    print(json.dumps({"ok": bool(pages), "pages": [str(path) for path in pages]}, ensure_ascii=False, indent=2))
    return 0 if pages else 1


def command_verify(args: argparse.Namespace) -> int:
    docx, pdf = Path(args.docx).resolve(), Path(args.pdf).resolve()
    output = Path(args.output).resolve() if args.output else default_report_path(docx)
    visual = Path(args.visual_qa).resolve() if args.visual_qa else None
    report = verify(docx, pdf, output, visual)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="DOCX/PDF 同源构建与验证")
    sub = parser.add_subparsers(dest="command", required=True)
    probe = sub.add_parser("probe")
    probe.set_defaults(func=command_probe)
    convert = sub.add_parser("convert-template")
    convert.add_argument("--input", required=True)
    convert.add_argument("--output", required=True)
    convert.set_defaults(func=command_convert)
    build = sub.add_parser("build")
    build.add_argument("--source", required=True)
    build.add_argument("--docx", required=True)
    build.add_argument("--pdf", required=True)
    build.add_argument("--reference-doc")
    build.set_defaults(func=command_build)
    render = sub.add_parser("render")
    render.add_argument("--pdf", required=True)
    render.add_argument("--output-dir", required=True)
    render.set_defaults(func=command_render)
    verify_parser = sub.add_parser("verify")
    verify_parser.add_argument("--docx", required=True)
    verify_parser.add_argument("--pdf", required=True)
    verify_parser.add_argument("--output")
    verify_parser.add_argument("--visual-qa")
    verify_parser.set_defaults(func=command_verify)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
