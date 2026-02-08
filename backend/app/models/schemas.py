from pydantic import BaseModel
from typing import List, Optional


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    document_id: Optional[str] = None  # Filter queries to specific document


class SourceReference(BaseModel):
    document_id: str
    filename: str
    page_numbers: List[int]
    relevance_score: float
    chunk_preview: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    sources: Optional[List[str]] = []
    source_documents: Optional[List[SourceReference]] = []


class DocumentInfo(BaseModel):
    id: str
    filename: str
    upload_date: str
    status: str
    file_type: str
    chunk_count: int
    file_size: Optional[int] = None


class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
    total: int


class UploadResponse(BaseModel):
    message: str
    document_id: str
    filename: str


class ImportRequest(BaseModel):
    source_type: str
    config: dict
    document_ids: Optional[List[str]] = None


class ImporterInfo(BaseModel):
    source_type: str
    display_name: str
    config_schema: dict


class ImportResponse(BaseModel):
    total_found: int
    imported: int
    failed: int
    errors: List[str]
    document_ids: List[str]
