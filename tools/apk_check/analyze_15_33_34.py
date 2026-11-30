#!/usr/bin/env python3
"""Reassemble the repository's split 15.33.34 ZIP and inspect its APK.

The original archive/APK is never committed or uploaded as an artifact.
Only text reports and small resource/source excerpts are retained.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARTS = [
    ROOT / "Vanced15.33" / "YouTube_Vanced15.zip.001",
    ROOT / "Vanced15.33" / "YouTube_Vanced15.zip.002",
    ROOT / "Vanced15.33" / "YouTube_Vanced15.zip.003",
]
TERMS = re.compile(
    r"comment|expand|arrow|playlist|library|dark.?theme|tint|drawable|"
    r"setOnClickListener|onClick|performClick|clickListener",
    re.IGNORECASE,
)


def run(command: list[str], *, check: bool = True) -> subprocess.CompletedProcess:
    print("+", " ".join(map(str, command)), flush=True)
    return subprocess.run(command, check=check, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_hits(decoded: Path, jadx_dir: Path, out: Path) -> tuple[str, str]:
    resource_lines: list[str] = []
    java_lines: list[str] = []

    res = decoded / "res"
    for path in sorted(res.rglob("*")) if res.exists() else []:
        if not path.is_file():
            continue
        rel = path.relative_to(decoded).as_posix()
        if path.suffix.lower() in {".xml", ".png", ".webp", ".jpg", ".jpeg"} and TERMS.search(rel):
            resource_lines.append(f"RESOURCE {rel}")
        if path.suffix.lower() == ".xml":
            try:
                lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            for number, line in enumerate(lines, 1):
                if TERMS.search(line):
                    resource_lines.append(f"  {number}: {line.strip()[:400]}")

    public_xml = decoded / "res" / "values" / "public.xml"
    if public_xml.exists():
        for number, line in enumerate(public_xml.read_text(errors="replace").splitlines(), 1):
            if TERMS.search(line):
                resource_lines.append(f"PUBLIC {number}: {line.strip()[:400]}")

    src = jadx_dir / "sources"
    for path in sorted(src.rglob("*.java")) if src.exists() else []:
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        matched = [(i, line.strip()) for i, line in enumerate(lines, 1) if TERMS.search(line)]
        if not matched:
            continue
        java_lines.append(f"JAVA {path.relative_to(src).as_posix()}")
        for number, line in matched[:35]:
            java_lines.append(f"  {number}: {line[:500]}")
        if len(matched) > 35:
            java_lines.append(f"  ... {len(matched) - 35} additional matching lines omitted")
        if len(java_lines) > 14000:
            java_lines.append("HIT LIMIT: remaining Java files were not emitted.")
            break

    resource_text = "\n".join(resource_lines) or "No matching resource names or XML lines found."
    java_text = "\n".join(java_lines) or "No matching decompiled Java identifiers or handlers found."
    (out / "resource-hits.txt").write_text(resource_text + "\n", encoding="utf-8")
    (out / "java-hits.txt").write_text(java_text + "\n", encoding="utf-8")
    return resource_text, java_text


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="analysis-output")
    args = parser.parse_args()
    out = (ROOT / args.output).resolve()
    out.mkdir(parents=True, exist_ok=True)
    integrity: list[str] = []
    report: list[str] = [
        "# YouTube Vanced 15.33.34 APK inspection",
        "",
        "This is a read-only inspection. No APK or application source was modified.",
        "The APK itself is intentionally excluded from the uploaded artifact.",
        "",
    ]

    missing = [str(p) for p in PARTS if not p.is_file()]
    if missing:
        raise SystemExit("Missing archive parts:\n" + "\n".join(missing))

    archive = out / "YouTube_Vanced15_reassembled.zip"
    with archive.open("wb") as dest:
        for part in PARTS:
            size = part.stat().st_size
            digest = sha256(part)
            integrity.append(f"{part.name}: {size} bytes; SHA-256 {digest}")
            with part.open("rb") as src:
                shutil.copyfileobj(src, dest, length=1024 * 1024)
    integrity.append(f"Reassembled archive: {archive.stat().st_size} bytes; SHA-256 {sha256(archive)}")

    extract_dir = out / "archive"
    extract_dir.mkdir(exist_ok=True)
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as zf:
            bad = zf.testzip()
            if bad:
                raise SystemExit(f"ZIP CRC failure in member: {bad}")
            names = zf.namelist()
            zf.extractall(extract_dir)
        integrity.append(f"Archive format: ZIP; CRC test passed; {len(names)} members")
    elif shutil.which("7z"):
        result = run(["7z", "x", "-y", f"-o{extract_dir}", str(archive)], check=False)
        if result.returncode:
            raise SystemExit("Archive is neither a valid ZIP nor extractable by 7z:\n" + result.stdout)
        integrity.append("Archive format: extracted with 7z (not a standard ZIP stream)")
    else:
        raise SystemExit("Concatenated parts are not a valid ZIP and 7z is unavailable.")

    apks = sorted(extract_dir.rglob("*.apk"), key=lambda p: p.stat().st_size, reverse=True)
    if not apks:
        raise SystemExit("Archive integrity passed, but no APK was found inside it.")
    apk = next((p for p in apks if p.name.lower() == "youtube_vanced15.apk"), apks[0])
    integrity.append("APK candidates: " + ", ".join(f"{p.name} ({p.stat().st_size} bytes)" for p in apks))
    integrity.append(f"Selected APK: {apk.relative_to(extract_dir)}; SHA-256 {sha256(apk)}")
    (out / "archive-integrity.txt").write_text("\n".join(integrity) + "\n", encoding="utf-8")

    decoded = out / "apktool-decoded"
    jadx_dir = out / "jadx"
    apktool = run(["apktool", "d", "-f", "-s", str(apk), "-o", str(decoded)], check=False)
    (out / "apktool.log").write_text(apktool.stdout, encoding="utf-8")
    jadx = run(["jadx", "--show-bad-code", "-d", str(jadx_dir), str(apk)], check=False)
    (out / "jadx.log").write_text(jadx.stdout, encoding="utf-8")

    resource_text, java_text = write_hits(decoded, jadx_dir, out)
    report.extend([
        "## Archive integrity",
        "",
        *[f"- {line}" for line in integrity],
        "",
        "## APK decoding",
        "",
        f"- apktool exit code: {apktool.returncode}",
        f"- JADX exit code: {jadx.returncode}",
        "- Decoded resource directory: analysis-output/apktool-decoded/res",
        "- Decompiled source directory: analysis-output/jadx/sources",
        "",
        "## Resource / layout / drawable matches",
        "",
        f"- Matching resource lines: {len(resource_text.splitlines())}",
        "- See resource-hits.txt for resource paths, XML references and public resource IDs.",
        "",
        "## Decompiled code / click-handler matches",
        "",
        f"- Matching Java lines: {len(java_text.splitlines())}",
        "- See java-hits.txt for comment, expand, playlist and click-handler matches.",
        "",
        "## Interpretation notes",
        "",
        "- A matching identifier is a lead, not proof that it is the active view or click target.",
        "- Obfuscated methods and generated/custom views may not contain readable names.",
        "- The exact expand control must be traced from the relevant comment renderer to its listener/endpoint before changing proxy output.",
        "- No UI patch has been applied by this workflow.",
    ])
    (out / "REPORT.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print((out / "REPORT.md").read_text(encoding="utf-8"))
    if apktool.returncode or jadx.returncode:
        print("WARNING: One or more decoders returned a non-zero exit code; inspect their logs.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        print(exc.stdout or str(exc), file=sys.stderr)
        raise
