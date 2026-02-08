"""
Project management router - handles project CRUD operations
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from pathlib import Path
import shutil

from ..models.database import get_db
from ..models.tables import User, Project, ProjectMember, ProjectMemberRole, Document, DocumentStatus
from ..models.schemas import (
    ProjectCreate, ProjectUpdate, ProjectInfo, ProjectDetail,
    ProjectListResponse, DocumentInfo
)
from ..routers.auth import get_current_user_from_session
from ..services.document_processor import get_document_processor
import uuid

router = APIRouter(prefix="/api/projects", tags=["projects"])

# Upload directory
UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/", response_model=ProjectDetail, status_code=status.HTTP_201_CREATED)
async def create_project(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    files: List[UploadFile] = File([]),
    current_user: User = Depends(get_current_user_from_session),
    db: Session = Depends(get_db)
):
    """
    Create a new project with optional document uploads
    Supports bulk PDF/DOC/DOCX upload
    """
    # Validate project name
    if not name or len(name.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Project name must be at least 2 characters long"
        )

    # Create project
    project = Project(
        name=name.strip(),
        description=description.strip() if description else None,
        created_by=current_user.id
    )
    db.add(project)
    db.flush()  # Get project ID without committing

    # Add creator as owner
    member = ProjectMember(
        project_id=project.id,
        user_id=current_user.id,
        role=ProjectMemberRole.OWNER
    )
    db.add(member)

    # Process uploaded files
    documents = []
    processor = get_document_processor()
    allowed_extensions = {'.pdf', '.doc', '.docx'}

    for file in files:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in allowed_extensions:
            continue  # Skip invalid files

        # Generate unique filename to avoid conflicts
        document_id = str(uuid.uuid4())
        safe_filename = f"{document_id}_{file.filename}"
        file_path = UPLOAD_DIR / safe_filename

        # Save file
        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save file {file.filename}: {str(e)}"
            )

        # Create document record
        doc = Document(
            document_id=document_id,
            project_id=project.id,
            filename=file.filename,
            file_path=str(file_path),
            file_type=file_ext[1:],  # Remove dot
            file_size=file_path.stat().st_size,
            status=DocumentStatus.PROCESSING
        )
        db.add(doc)
        db.flush()

        # Process document in background (for now, synchronous)
        try:
            processor.process_document(
                file_path=file_path,
                filename=file.filename,
                document_id=document_id,
                project_id=project.id
            )
            doc.status = DocumentStatus.COMPLETED
            doc.chunk_count = processor.get_document_chunk_count(document_id)
        except Exception as e:
            doc.status = DocumentStatus.FAILED
            print(f"Failed to process document {file.filename}: {str(e)}")

        documents.append(doc)

    db.commit()
    db.refresh(project)

    # Build response
    return ProjectDetail(
        id=project.id,
        name=project.name,
        description=project.description,
        created_by=project.created_by,
        created_at=project.created_at.isoformat(),
        updated_at=project.updated_at.isoformat(),
        documents=[
            DocumentInfo(
                id=doc.document_id,
                filename=doc.filename,
                upload_date=doc.upload_date.isoformat(),
                status=doc.status.value,
                file_type=doc.file_type,
                chunk_count=doc.chunk_count,
                file_size=doc.file_size
            )
            for doc in documents
        ]
    )


@router.get("/", response_model=ProjectListResponse)
async def list_projects(
    current_user: User = Depends(get_current_user_from_session),
    db: Session = Depends(get_db)
):
    """
    List all projects the current user has access to
    """
    # Get projects where user is a member
    projects = db.query(Project).join(ProjectMember).filter(
        ProjectMember.user_id == current_user.id
    ).order_by(Project.updated_at.desc()).all()

    project_list = []
    for project in projects:
        doc_count = db.query(Document).filter(Document.project_id == project.id).count()
        project_list.append(
            ProjectInfo(
                id=project.id,
                name=project.name,
                description=project.description,
                created_by=project.created_by,
                created_at=project.created_at.isoformat(),
                updated_at=project.updated_at.isoformat(),
                document_count=doc_count
            )
        )

    return ProjectListResponse(
        projects=project_list,
        total=len(project_list)
    )


@router.get("/{project_id}", response_model=ProjectDetail)
async def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user_from_session),
    db: Session = Depends(get_db)
):
    """
    Get project details including all documents
    """
    # Check if user has access to project
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == current_user.id
    ).first()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project"
        )

    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Get all documents
    documents = db.query(Document).filter(Document.project_id == project_id).all()

    return ProjectDetail(
        id=project.id,
        name=project.name,
        description=project.description,
        created_by=project.created_by,
        created_at=project.created_at.isoformat(),
        updated_at=project.updated_at.isoformat(),
        documents=[
            DocumentInfo(
                id=doc.document_id,
                filename=doc.filename,
                upload_date=doc.upload_date.isoformat(),
                status=doc.status.value,
                file_type=doc.file_type,
                chunk_count=doc.chunk_count,
                file_size=doc.file_size
            )
            for doc in documents
        ]
    )


@router.put("/{project_id}", response_model=ProjectInfo)
async def update_project(
    project_id: int,
    update: ProjectUpdate,
    current_user: User = Depends(get_current_user_from_session),
    db: Session = Depends(get_db)
):
    """
    Update project details (name, description)
    """
    # Check if user is owner
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == current_user.id,
        ProjectMember.role == ProjectMemberRole.OWNER
    ).first()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owners can update project details"
        )

    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Update fields
    if update.name is not None:
        project.name = update.name.strip()
    if update.description is not None:
        project.description = update.description.strip()

    db.commit()
    db.refresh(project)

    doc_count = db.query(Document).filter(Document.project_id == project.id).count()

    return ProjectInfo(
        id=project.id,
        name=project.name,
        description=project.description,
        created_by=project.created_by,
        created_at=project.created_at.isoformat(),
        updated_at=project.updated_at.isoformat(),
        document_count=doc_count
    )


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user_from_session),
    db: Session = Depends(get_db)
):
    """
    Delete a project and all its documents
    """
    # Check if user is owner
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == current_user.id,
        ProjectMember.role == ProjectMemberRole.OWNER
    ).first()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owners can delete projects"
        )

    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Delete physical files and ChromaDB entries
    documents = db.query(Document).filter(Document.project_id == project_id).all()
    processor = get_document_processor()

    for doc in documents:
        # Delete physical file
        try:
            file_path = Path(doc.file_path)
            if file_path.exists():
                file_path.unlink()
        except Exception as e:
            print(f"Failed to delete file {doc.file_path}: {str(e)}")

        # Delete from ChromaDB
        try:
            processor.delete_document(doc.document_id)
        except Exception as e:
            print(f"Failed to delete document from ChromaDB {doc.document_id}: {str(e)}")

    # Delete project (cascade will delete members and documents)
    db.delete(project)
    db.commit()

    return {"message": f"Project '{project.name}' deleted successfully"}
