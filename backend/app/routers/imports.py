from fastapi import APIRouter, HTTPException
from typing import List

from app.models.schemas import ImportRequest, ImportResponse, ImporterInfo
from app.services.import_service import run_import
from app.services.importers.registry import list_importers, get_importer

router = APIRouter()


@router.get("/sources", response_model=List[ImporterInfo])
async def get_import_sources():
    """List all available import sources with their configuration schemas."""
    return list_importers()


@router.post("/preview")
async def preview_import(request: ImportRequest):
    """Preview documents available for import without actually importing them."""
    try:
        importer = get_importer(request.source_type)
        importer.validate_config(request.config)
        documents = importer.list_documents(request.config)
        return {"documents": documents, "total": len(documents)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error previewing import: {str(e)}")


@router.post("/", response_model=ImportResponse)
async def import_documents(request: ImportRequest):
    """Trigger an import from an external source."""
    try:
        result = run_import(
            source_type=request.source_type,
            config=request.config,
            document_ids=request.document_ids,
        )
        return ImportResponse(
            total_found=result.total_found,
            imported=result.imported,
            failed=result.failed,
            errors=result.errors,
            document_ids=result.document_ids,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Import failed: {str(e)}")
