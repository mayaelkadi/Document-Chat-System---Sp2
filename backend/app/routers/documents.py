from fastapi import APIRouter, UploadFile, File, HTTPException, Query, Depends
from fastapi.responses import FileResponse
from pathlib import Path
import shutil
from typing import Optional
from collections import defaultdict
import logging
from sqlalchemy.orm import Session

from app.models.schemas import UploadResponse, DocumentInfo, DocumentListResponse
from app.models.database import get_db
from app.models.tables import Document
from app.services.document_processor import get_document_processor

router = APIRouter()
logger = logging.getLogger(__name__)

# Use absolute path to uploads directory
BACKEND_DIR = Path(__file__).parent.parent.parent
UPLOAD_DIR = BACKEND_DIR / "uploads"

ALLOWED_EXTENSIONS = {'.pdf', '.doc', '.docx'}


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document"""
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    upload_path = None
    try:
        # Save uploaded file (in backend/uploads directory)
        upload_path = UPLOAD_DIR / file.filename
        upload_path.parent.mkdir(exist_ok=True, parents=True)
        logger.info(f"Uploading file: {file.filename} to {upload_path}")

        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Process the document
        processor = get_document_processor()
        document_id = processor.process_document(upload_path, file.filename)

        return UploadResponse(
            message="Document uploaded and processed successfully",
            document_id=document_id,
            filename=file.filename
        )
    except Exception as e:
        # Clean up on error
        if upload_path and upload_path.exists():
            try:
                upload_path.unlink()
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@router.get("/list", response_model=DocumentListResponse)
async def list_documents(
    filename: Optional[str] = Query(None, description="Filter by filename substring"),
    file_type: Optional[str] = Query(None, description="Filter by file type: pdf, doc, docx"),
    sort_by: Optional[str] = Query("upload_date", description="Sort field: upload_date, filename"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc, desc"),
):
    """List all processed documents with optional filtering"""
    try:
        processor = get_document_processor()
        collection = processor.collection

        all_data = collection.get(include=["metadatas"])

        if not all_data or not all_data.get("metadatas"):
            return DocumentListResponse(documents=[], total=0)

        # Aggregate by document_id (each chunk has its own entry)
        doc_map = defaultdict(lambda: {
            "filename": "",
            "upload_date": "",
            "chunk_count": 0,
            "file_type": "",
        })

        for meta in all_data["metadatas"]:
            doc_id = meta.get("document_id", "")
            if not doc_id:
                continue
            entry = doc_map[doc_id]
            entry["filename"] = meta.get("filename", "")
            entry["upload_date"] = meta.get("upload_date", "")
            entry["chunk_count"] += 1
            ext = Path(meta.get("filename", "")).suffix.lower().lstrip(".")
            entry["file_type"] = ext if ext else "unknown"

        documents = []
        for doc_id, info in doc_map.items():
            upload_path = UPLOAD_DIR / info["filename"]
            file_size = upload_path.stat().st_size if upload_path.exists() else None

            documents.append(DocumentInfo(
                id=doc_id,
                filename=info["filename"],
                upload_date=info["upload_date"],
                status="processed",
                file_type=info["file_type"],
                chunk_count=info["chunk_count"],
                file_size=file_size,
            ))

        # Apply filters
        if filename:
            documents = [d for d in documents if filename.lower() in d.filename.lower()]
        if file_type:
            documents = [d for d in documents if d.file_type == file_type.lower()]

        # Sort
        reverse = sort_order == "desc"
        if sort_by == "filename":
            documents.sort(key=lambda d: d.filename.lower(), reverse=reverse)
        else:
            documents.sort(key=lambda d: d.upload_date, reverse=reverse)

        return DocumentListResponse(documents=documents, total=len(documents))

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")


@router.get("/{document_id}/file")
async def get_document_file(document_id: str, db: Session = Depends(get_db)):
    """Serve the original uploaded file for viewing"""
    try:
        logger.info(f"Serving file for document_id: {document_id}")

        # First, check if document exists in database (new system)
        doc = db.query(Document).filter(Document.document_id == document_id).first()

        if doc:
            # Document found in database - use stored file_path
            file_path = Path(doc.file_path)
            filename = doc.filename
            logger.info(f"Found document in database. File path: {file_path}")
        else:
            # Fallback to ChromaDB metadata (old system or migrated docs)
            logger.info(f"Document not in database, checking ChromaDB metadata")
            processor = get_document_processor()

            try:
                results = processor.collection.get(
                    where={"document_id": {"$eq": document_id}},
                    include=["metadatas"],
                    limit=1,
                )
            except:
                results = processor.collection.get(
                    where={"document_id": document_id},
                    include=["metadatas"],
                    limit=1,
                )

            if not results or not results.get("metadatas") or not results["metadatas"]:
                logger.error(f"Document not found in database or ChromaDB: {document_id}")
                raise HTTPException(status_code=404, detail="Document not found")

            filename = results["metadatas"][0].get("filename", "")
            if not filename:
                logger.error(f"Filename not found in metadata for document_id: {document_id}")
                raise HTTPException(status_code=404, detail="Filename not found in metadata")

            # Try to find the file - check multiple possible locations
            file_path = UPLOAD_DIR / filename

            # If not found with original name, try with UUID prefix
            if not file_path.exists():
                # Look for files that end with the original filename
                possible_files = list(UPLOAD_DIR.glob(f"*_{filename}"))
                if possible_files:
                    file_path = possible_files[0]
                    logger.info(f"Found file with UUID prefix: {file_path}")

        if not file_path.exists():
            logger.error(f"File not found on disk: {file_path}")
            # List files in upload directory for debugging
            logger.error(f"Files in upload directory: {list(UPLOAD_DIR.glob('*'))}")
            raise HTTPException(status_code=404, detail=f"File not found on disk: {file_path.name}")

        media_types = {
            ".pdf": "application/pdf",
            ".doc": "application/msword",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }
        media_type = media_types.get(file_path.suffix.lower(), "application/octet-stream")

        # For PDFs, we want inline display, not download
        if file_path.suffix.lower() == '.pdf':
            # Encode filename for Content-Disposition header (RFC 5987)
            # Use ASCII-safe fallback and UTF-8 encoded filename
            import urllib.parse
            encoded_filename = urllib.parse.quote(filename)

            return FileResponse(
                path=str(file_path),
                media_type=media_type,
                headers={
                    "Content-Disposition": f"inline; filename*=UTF-8''{encoded_filename}",
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET, OPTIONS",
                    "Access-Control-Allow-Headers": "Content-Type"
                }
            )
        else:
            return FileResponse(
                path=str(file_path),
                media_type=media_type,
                filename=filename,
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error serving file: {str(e)}")
