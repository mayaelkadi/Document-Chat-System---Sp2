from pydantic import BaseModel
from typing import List, Optional


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    project_id: Optional[int] = None  # Filter queries to specific project (searches all docs in project)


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


# Authentication schemas
class LoginRequest(BaseModel):
    username: str


class LoginResponse(BaseModel):
    session_id: str
    username: str
    user_id: int


class UserInfo(BaseModel):
    id: int
    username: str
    created_at: str


# Project schemas
class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class ProjectInfo(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    created_by: int
    created_at: str
    updated_at: str
    document_count: int


class ProjectDetail(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    created_by: int
    created_at: str
    updated_at: str
    documents: List[DocumentInfo]


class ProjectListResponse(BaseModel):
    projects: List[ProjectInfo]
    total: int
