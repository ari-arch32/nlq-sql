from __future__ import annotations

import re
from dataclasses import dataclass

from backend.ingestion.models import TableMetadata


UNSAFE_KEYWORDS = {
    "alter",
    "attach",
    "create",
    "delete",
    "detach",
    "drop",
    "insert",
    "pragma",
    "replace",
    "truncate",
    "update",
    "vacuum",
}

SQL_KEYWORDS = {
    "and",
    "as",
    "asc",
    "between",
    "by",
    "case",
    "cast",
    "collate",
    "count",
    "cross",
    "desc",
    "distinct",
    "else",
    "end",
    "from",
    "group",
    "having",
    "in",
    "inner",
    "is",
    "join",
    "left",
    "like",
    "limit",
    "max",
    "min",
    "not",
    "null",
    "offset",
    "on",
    "or",
    "order",
    "outer",
    "right",
    "round",
    "select",
    "sum",
    "then",
    "when",
    "where",
    "with",
}

SQLITE_TYPE_NAMES = {
    "blob",
    "integer",
    "numeric",
    "real",
    "text",
}


@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    sql: str | None
    reason: str | None = None


def validate_readonly_sql(sql: str, tables: list[TableMetadata] | None = None) -> ValidationResult:
    normalized = sql.strip()
    if not normalized:
        return ValidationResult(False, None, "Generated SQL is empty.")

    if _has_multiple_statements(normalized):
        return ValidationResult(False, None, "Only one read-only SQL statement is allowed.")

    first_token = normalized.split(maxsplit=1)[0].lower()
    if first_token not in {"select", "with"}:
        return ValidationResult(False, None, "Only read-only SELECT queries are allowed.")

    function_names = _extract_function_names(normalized)
    tokens = {token.lower() for token in re.findall(r"[A-Za-z_]+", normalized)} - function_names
    unsafe = sorted(tokens.intersection(UNSAFE_KEYWORDS))
    if unsafe:
        return ValidationResult(False, None, f"Unsafe SQL operation rejected: {', '.join(unsafe)}.")

    if tables is not None:
        schema_validation = _validate_schema_references(normalized, tables)
        if not schema_validation.is_valid:
            return schema_validation

    return ValidationResult(True, normalized.rstrip(";"), None)


def _has_multiple_statements(sql: str) -> bool:
    in_single = False
    in_double = False
    for index, char in enumerate(sql):
        previous = sql[index - 1] if index else ""
        if char == "'" and not in_double and previous != "\\":
            in_single = not in_single
        elif char == '"' and not in_single and previous != "\\":
            in_double = not in_double
        elif char == ";" and not in_single and not in_double and sql[index + 1 :].strip():
            return True
    return False


def _validate_schema_references(sql: str, tables: list[TableMetadata]) -> ValidationResult:
    table_fields = {
        table.table_name.lower(): {field.column_name.lower() for field in table.fields}
        for table in tables
    }
    known_fields = set().union(*table_fields.values()) if table_fields else set()
    cte_names = _extract_cte_names(sql)
    derived_aliases = _extract_derived_table_aliases(sql)
    output_aliases = set(_extract_output_aliases(sql))
    derived_fields = known_fields | output_aliases
    for name in cte_names | derived_aliases:
        table_fields[name] = derived_fields

    known_tables = set(table_fields)
    known_fields = set().union(*table_fields.values()) if table_fields else set()

    sanitized = _strip_string_literals(sql)
    table_refs = _extract_table_references(sanitized)
    aliases = {alias.lower(): table.lower() for table, alias in table_refs if alias}
    aliases |= {alias: alias for alias in derived_aliases}
    referenced_tables = {table.lower() for table, _alias in table_refs}

    unknown_tables = sorted(table for table in referenced_tables if table not in known_tables)
    if unknown_tables:
        return ValidationResult(False, None, f"Unknown table name: {', '.join(unknown_tables)}.")

    qualified_error = _validate_qualified_fields(sanitized, aliases, table_fields)
    if qualified_error:
        return ValidationResult(False, None, qualified_error)

    ignored = SQL_KEYWORDS | SQLITE_TYPE_NAMES | known_tables | set(aliases) | output_aliases
    ignored |= _extract_function_names(sanitized)

    quoted_identifiers = {identifier.lower() for identifier in re.findall(r'"([^"]+)"', sanitized)}
    unknown_quoted = sorted(
        identifier
        for identifier in quoted_identifiers
        if identifier not in known_tables | known_fields | set(aliases) | output_aliases
    )
    if unknown_quoted:
        return ValidationResult(False, None, f"Unknown field name: {', '.join(unknown_quoted)}.")

    bare_sql = re.sub(r'"[^"]+"', " ", sanitized)
    bare_tokens = {token.lower() for token in re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", bare_sql)}
    candidates = bare_tokens - ignored
    unknown_fields = sorted(token for token in candidates if token not in known_fields)
    if unknown_fields:
        return ValidationResult(False, None, f"Unknown field name: {', '.join(unknown_fields)}.")

    return ValidationResult(True, sql.rstrip(";"), None)


def _strip_string_literals(sql: str) -> str:
    return re.sub(r"'(?:''|[^'])*'", "''", sql)


def _extract_function_names(sql: str) -> set[str]:
    return {
        match.group(1).lower()
        for match in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(", sql)
    }


def _extract_table_references(sql: str) -> list[tuple[str, str | None]]:
    references: list[tuple[str, str | None]] = []
    pattern = re.compile(
        r"\b(?:from|join)\s+(?:\"(?P<quoted>[^\"]+)\"|(?P<bare>[A-Za-z_][A-Za-z0-9_]*))"
        r"(?:\s+(?:as\s+)?(?P<alias>[A-Za-z_][A-Za-z0-9_]*))?",
        flags=re.IGNORECASE,
    )
    for match in pattern.finditer(sql):
        table = match.group("quoted") or match.group("bare")
        alias = match.group("alias")
        if alias and alias.lower() in SQL_KEYWORDS:
            alias = None
        references.append((table, alias))
    return references


def _extract_cte_names(sql: str) -> set[str]:
    normalized = sql.strip()
    if not normalized.lower().startswith("with"):
        return set()

    names: set[str] = set()
    for match in re.finditer(
        r"(?:\bwith\b|,)\s*(?:recursive\s+)?(?:\"(?P<quoted>[^\"]+)\"|(?P<bare>[A-Za-z_][A-Za-z0-9_]*))\s+as\s*\(",
        normalized,
        flags=re.IGNORECASE,
    ):
        names.add((match.group("quoted") or match.group("bare")).lower())
    return names


def _extract_derived_table_aliases(sql: str) -> set[str]:
    aliases: set[str] = set()
    pattern = re.compile(
        r"\)\s+(?:as\s+)?(?:\"(?P<quoted>[^\"]+)\"|(?P<bare>[A-Za-z_][A-Za-z0-9_]*))"
        r"(?=\s*(?:on|where|join|cross|left|right|inner|outer|group|order|having|limit|,|$))",
        flags=re.IGNORECASE,
    )
    for match in pattern.finditer(sql):
        alias = (match.group("quoted") or match.group("bare")).lower()
        if alias not in SQL_KEYWORDS:
            aliases.add(alias)
    return aliases


def _validate_qualified_fields(
    sql: str,
    aliases: dict[str, str],
    table_fields: dict[str, set[str]],
) -> str | None:
    pattern = re.compile(
        r"(?:\"(?P<qleft>[^\"]+)\"|(?P<left>[A-Za-z_][A-Za-z0-9_]*))"
        r"\s*\.\s*"
        r"(?:\"(?P<qright>[^\"]+)\"|(?P<right>[A-Za-z_][A-Za-z0-9_]*))",
        flags=re.IGNORECASE,
    )
    for match in pattern.finditer(sql):
        qualifier = (match.group("qleft") or match.group("left")).lower()
        field = (match.group("qright") or match.group("right")).lower()
        table_name = aliases.get(qualifier, qualifier)
        if table_name not in table_fields:
            return f"Unknown table or alias name: {qualifier}."
        if field not in table_fields[table_name]:
            return f"Unknown field name: {field}."
    return None


def _extract_output_aliases(sql: str) -> set[str]:
    aliases = {
        match.group(1).lower()
        for match in re.finditer(r"\bas\s+([A-Za-z_][A-Za-z0-9_]*)", sql, flags=re.IGNORECASE)
    }
    aliases |= {
        match.group(1).lower()
        for match in re.finditer(r'\bas\s+"([^"]+)"', sql, flags=re.IGNORECASE)
    }
    return aliases
