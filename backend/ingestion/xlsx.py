from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from backend.ingestion.errors import IngestionError

NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pkgrel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


class WorkbookSheet:
    def __init__(self, name: str, rows: list[list[str]]) -> None:
        self.name = name
        self.rows = rows


def read_workbook(path: Path) -> list[WorkbookSheet]:
    try:
        with zipfile.ZipFile(path) as archive:
            shared_strings = _read_shared_strings(archive)
            sheet_targets = _read_sheet_targets(archive)
            sheets: list[WorkbookSheet] = []
            for name, target in sheet_targets:
                rows = _read_sheet_rows(archive, target, shared_strings)
                if rows:
                    sheets.append(WorkbookSheet(name, rows))
            return sheets
    except (KeyError, zipfile.BadZipFile, ElementTree.ParseError) as exc:
        raise IngestionError("The uploaded workbook could not be parsed.") from exc


def _read_shared_strings(archive: zipfile.ZipFile) -> list[str]:
    try:
        root = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
    except KeyError:
        return []

    strings: list[str] = []
    for item in root.findall("main:si", NS):
        pieces = [text.text or "" for text in item.findall(".//main:t", NS)]
        strings.append("".join(pieces))
    return strings


def _read_sheet_targets(archive: zipfile.ZipFile) -> list[tuple[str, str]]:
    workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
    rels = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    rel_by_id = {
        rel.attrib["Id"]: rel.attrib["Target"]
        for rel in rels.findall("pkgrel:Relationship", NS)
        if rel.attrib.get("Target")
    }

    sheets: list[tuple[str, str]] = []
    for sheet in workbook.findall("main:sheets/main:sheet", NS):
        rel_id = sheet.attrib.get(f"{{{NS['rel']}}}id")
        if not rel_id or rel_id not in rel_by_id:
            continue
        target = rel_by_id[rel_id]
        if not target.startswith("xl/"):
            target = f"xl/{target.lstrip('/')}"
        sheets.append((sheet.attrib.get("name", "Sheet"), target))
    return sheets


def _read_sheet_rows(
    archive: zipfile.ZipFile, target: str, shared_strings: list[str]
) -> list[list[str]]:
    root = ElementTree.fromstring(archive.read(target))
    rows: list[list[str]] = []
    for row in root.findall(".//main:sheetData/main:row", NS):
        values: list[str] = []
        for cell in row.findall("main:c", NS):
            column_index = _column_index(cell.attrib.get("r", "A1"))
            while len(values) < column_index - 1:
                values.append("")
            values.append(_cell_value(cell, shared_strings))
        rows.append(values)
    return rows


def _cell_value(cell: ElementTree.Element, shared_strings: list[str]) -> str:
    cell_type = cell.attrib.get("t")
    value = cell.find("main:v", NS)
    if cell_type == "inlineStr":
        return "".join(text.text or "" for text in cell.findall(".//main:t", NS))
    if value is None or value.text is None:
        return ""
    if cell_type == "s":
        try:
            return shared_strings[int(value.text)]
        except (ValueError, IndexError):
            return ""
    return value.text


def _column_index(reference: str) -> int:
    letters = re.match(r"[A-Z]+", reference.upper())
    if not letters:
        return 1
    index = 0
    for letter in letters.group(0):
        index = index * 26 + (ord(letter) - ord("A") + 1)
    return index
