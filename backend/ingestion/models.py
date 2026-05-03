from pydantic import BaseModel


class FieldMetadata(BaseModel):
    source_name: str
    column_name: str
    data_type: str


class TableMetadata(BaseModel):
    source_workbook: str
    source_sheet: str
    table_name: str
    fields: list[FieldMetadata]
    row_count: int


class IngestionResult(BaseModel):
    status: str
    tables: list[TableMetadata]
    message: str
