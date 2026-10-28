# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic, fictional documents for guarded public-form experiments."""

from __future__ import annotations

from pathlib import Path

from applypilot.profile_v2 import DocumentKind, DocumentVariant


def _pdf(lines: tuple[str, ...]) -> bytes:
    """Build a tiny one-page PDF without adding timestamps or host metadata."""
    escaped = [line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for line in lines]
    commands = ["BT", "/F1 11 Tf", "72 720 Td"]
    for index, line in enumerate(escaped):
        if index:
            commands.append("0 -18 Td")
        commands.append(f"({line}) Tj")
    commands.append("ET")
    stream = ("\n".join(commands) + "\n").encode("ascii")
    objects = (
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    )
    document = bytearray(b"%PDF-1.4\n%ApplyPilot synthetic fixture\n")
    offsets = [0]
    for number, obj in enumerate(objects, 1):
        offsets.append(len(document))
        document.extend(f"{number} 0 obj\n".encode("ascii") + obj + b"\nendobj\n")
    xref = len(document)
    document.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    document.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        document.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    document.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii")
    )
    return bytes(document)


def synthetic_documents(directory: Path) -> tuple[DocumentVariant, DocumentVariant]:
    """Write reviewed Morgan Example documents into *directory* and return their variants."""
    directory.mkdir(parents=True, exist_ok=True)
    specifications = (
        ("morgan-example-resume.pdf", DocumentKind.RESUME, (
            "Morgan Example", "morgan.example@example.test", "Fictional applicant resume",
            "Software engineering experience", "Python, testing, and accessible web applications",
        )),
        ("morgan-example-cover-letter.pdf", DocumentKind.COVER_LETTER, (
            "Morgan Example", "Fictional applicant cover letter", "Dear Hiring Team,",
            "I am applying with the synthetic ApplyPilot benchmark profile.", "Sincerely, Morgan Example",
        )),
    )
    variants = []
    for filename, kind, lines in specifications:
        path = directory / filename
        path.write_bytes(_pdf(lines))
        variants.append(DocumentVariant(
            document_id=filename.removesuffix(".pdf"), kind=kind, path=str(path), applicant_reviewed=True,
            labels=["synthetic", "fictional"],
        ))
    return variants[0], variants[1]
