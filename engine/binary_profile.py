"""Hash-bound binary detection for target-agnostic recovery bundles."""

from __future__ import annotations

import datetime
import hashlib
import pathlib
import re
from typing import Any

SCHEMA_VERSION = 1
SIGNATURES: dict[bytes, tuple[str, str | None, str]] = {
    b"Portions Copyright (c) 1983,92 Borland": ("turbo-pascal-7", "pascal", "strong"),
    b"Turbo Pascal": ("turbo-pascal", "pascal", "strong"),
    b"Runtime error": ("borland-rtl", "pascal", "strong"),
    b"Borland": ("borland", None, "medium"),
    b"Open Watcom": ("open-watcom", "c", "strong"),
    b"Watcom": ("watcom", "c", "medium"),
    b"DJGPP": ("djgpp", "c", "strong"),
    b"go32": ("djgpp", "c", "medium"),
    b"MSVCRT": ("msvc", "c", "medium"),
    b"Microsoft Visual": ("msvc", "c", "strong"),
    b"GCC: ": ("gcc", "c", "strong"),
    b"psy-q": ("psy-q", "c", "strong"),
    b"Psy-Q": ("psy-q", "c", "strong"),
    b"GNU C": ("gcc", "c", "medium"),
    b"clang version": ("clang", "c", "medium"),
    b"rustc": ("rustc", "rust", "medium"),
    b"go1.": ("go", "go", "medium"),
}
_MACHINE_NAMES = {
    0x014C: "i386",
    0x8664: "x86_64",
    0x01C0: "arm",
    0xAA64: "aarch64",
    0x0200: "ia64",
    0x01F0: "powerpc",
    0x01F1: "powerpc64",
    0x5032: "riscv32",
    0x5064: "riscv64",
}
_ELF_MACHINES = {
    3: "i386",
    62: "x86_64",
    40: "arm",
    183: "aarch64",
    20: "powerpc",
    21: "powerpc64",
    243: "riscv32",
    248: "riscv64",
}
_MACHO_MACHINES = {
    7: "i386",
    0x01000007: "x86_64",
    12: "arm",
    0x0100000C: "aarch64",
}


def sha256_path(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _format_details(head: bytes) -> dict[str, Any]:
    if head.startswith(b"\x7fELF"):
        elf_class = {1: 32, 2: 64}.get(head[4], 0)
        endianness = {1: "little", 2: "big"}.get(head[5], "unknown")
        if endianness == "little":
            machine_code = int.from_bytes(head[18:20], "little")
        elif endianness == "big":
            machine_code = int.from_bytes(head[18:20], "big")
        else:
            machine_code = 0
        return {
            "format": "elf",
            "platform": "elf",
            "isa": _ELF_MACHINES.get(machine_code, f"elf-machine-{machine_code}"),
            "bitness": elf_class or None,
            "endianness": endianness,
        }
    if head.startswith(b"MZ"):
        pe_offset = int.from_bytes(head[0x3C:0x40], "little") if len(head) >= 0x40 else 0
        if pe_offset and head[pe_offset:pe_offset + 4] == b"PE\0\0":
            machine = int.from_bytes(head[pe_offset + 4:pe_offset + 6], "little")
            return {
                "format": "pe",
                "platform": "windows",
                "isa": _MACHINE_NAMES.get(machine, f"pe-machine-{machine:#x}"),
                "bitness": 64 if machine in (0x8664, 0xAA64) else 32,
                "endianness": "little",
            }
        return {
            "format": "mz",
            "platform": "dos",
            "isa": "x86",
            "bitness": 16,
            "endianness": "little",
        }
    for magic, name, machine in (
        (b"\xfe\xed\xfa\xce", "macho32", 7),
        (b"\xce\xfa\xed\xfe", "macho32", 7),
        (b"\xfe\xed\xfa\xcf", "macho64", 0x01000007),
        (b"\xcf\xfa\xed\xfe", "macho64", 0x01000007),
        (b"\xca\xfe\xba\xbe", "macho-fat", 0),
    ):
        if head.startswith(magic):
            endianness = "little" if magic[0] in (0xCE, 0xCF) else "big"
            return {
                "format": name,
                "platform": "mach-o",
                "isa": _MACHO_MACHINES.get(machine, "unknown"),
                "bitness": 64 if machine & 0x01000000 else 32,
                "endianness": endianness,
            }
    return {
        "format": "unknown",
        "platform": "unknown",
        "isa": "unknown",
        "bitness": None,
        "endianness": "unknown",
    }


def signature_detection(blob: bytes) -> dict[str, Any]:
    low = blob.lower()
    evidence: list[str] = []
    strong_languages: dict[str, int] = {}
    strong_compilers: dict[str, int] = {}
    medium_compilers: dict[str, int] = {}
    for signature, (label, language, strength) in SIGNATURES.items():
        if signature.lower() not in low:
            continue
        snippet = signature.decode("ascii", "replace")
        evidence.append(f'"{snippet}" ({strength})')
        if strength == "strong":
            if language:
                strong_languages[language] = strong_languages.get(language, 0) + 1
            strong_compilers[label] = strong_compilers.get(label, 0) + 1
        else:
            medium_compilers[label] = medium_compilers.get(label, 0) + 1
    return {
        "languages": strong_languages,
        "strong_compilers": strong_compilers,
        "medium_compilers": medium_compilers,
        "evidence": evidence,
    }


def _ranked(values: dict[str, int]) -> list[str]:
    return [name for name, _ in sorted(values.items(), key=lambda item: (-item[1], item[0]))]


def detect(binary: pathlib.Path) -> dict[str, Any]:
    path = pathlib.Path(binary)
    if not path.is_file():
        raise FileNotFoundError(f"binary not found: {path}")
    blob = path.read_bytes()
    head = blob[:0x1000]
    details = _format_details(head)
    signatures = signature_detection(blob[:4 * 1024 * 1024])
    language_candidates = _ranked(signatures["languages"])
    compiler_candidates = _ranked(signatures["strong_compilers"] or signatures["medium_compilers"])
    language = language_candidates[0] if language_candidates else "unknown"
    compiler = compiler_candidates[0] if compiler_candidates else "unknown"
    if language == "unknown" and compiler in ("turbo-pascal-7", "borland-rtl") and details["format"] == "mz":
        language = "pascal"
    if language == "unknown" and compiler in ("gcc", "clang", "msvc", "djgpp", "watcom", "open-watcom"):
        language = "c"
    if signatures["strong_compilers"] or signatures["languages"]:
        confidence = "high"
    elif signatures["medium_compilers"]:
        confidence = "medium"
    else:
        confidence = "low"
    return {
        "schema_version": SCHEMA_VERSION,
        "binary": {
            "path": str(path.resolve()),
            "name": path.name,
            "size_bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
        },
        "format": details["format"],
        "platform": details["platform"],
        "isa": details["isa"],
        "bitness": details["bitness"],
        "endianness": details["endianness"],
        "language": {
            "value": language,
            "confidence": confidence,
            "candidates": language_candidates,
            "evidence": signatures["evidence"],
        },
        "compiler": {
            "value": compiler,
            "confidence": confidence,
            "candidates": compiler_candidates,
        },
        "toolchain": {
            "compiler": compiler,
            "platform": details["platform"],
            "language": language,
            "compiler_confidence": confidence,
        },
        "relocations": _relocation_summary(blob, details["format"]),
        "detected_at": datetime.datetime.now(datetime.UTC).isoformat(),
    }


def _relocation_summary(blob: bytes, fmt: str) -> dict[str, Any]:
    if fmt == "mz" and len(blob) >= 0x1C:
        offset = int.from_bytes(blob[0x18:0x1A], "little")
        count = int.from_bytes(blob[0x0C:0x0E], "little")
        entries = []
        for index in range(count):
            start = offset + index * 4
            if start + 4 > len(blob):
                break
            value = blob[start:start + 4]
            entries.append({
                "offset": int.from_bytes(value[:2], "little"),
                "segment": int.from_bytes(value[2:], "little"),
            })
        return {
            "status": "ready" if count == len(entries) else "partial",
            "method": "mz-relocation-table",
            "entries": entries,
        }
    return {"status": "absent", "method": f"no-relocation-parser:{fmt}", "entries": []}


def toolchain_yaml(profile: dict[str, Any]) -> str:
    toolchain = profile["toolchain"]
    lines = [
        f"slug: {profile['binary']['name']}",
        f"compiler: {toolchain['compiler']}",
        f"compiler_confidence: {toolchain['compiler_confidence']}",
        f"language: {toolchain['language']}",
        f"platform: {toolchain['platform']}",
        "generated_by: engine.binary_profile",
    ]
    if profile["language"]["evidence"]:
        lines.append("evidence:")
    for evidence in profile["language"]["evidence"]:
        cleaned = re.sub(r"[\r\n]+", " ", evidence)
        lines.append(f"  - {cleaned}")
    return "\n".join(lines) + "\n"
