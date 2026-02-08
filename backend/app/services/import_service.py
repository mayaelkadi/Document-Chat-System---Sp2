from pathlib import Path
from typing import List, Optional
from app.services.document_processor import get_document_processor
from app.services.importers.registry import get_importer
from app.services.importers.base import ImportResult

# Use absolute path to uploads directory
BACKEND_DIR = Path(__file__).parent.parent.parent
UPLOAD_DIR = BACKEND_DIR / "uploads"

ALLOWED_EXTENSIONS = {'.pdf', '.doc', '.docx'}


def run_import(source_type: str, config: dict, document_ids: Optional[List[str]] = None) -> ImportResult:
    """Run an import operation.

    Args:
        source_type: which importer to use
        config: source-specific configuration
        document_ids: optional list of specific document IDs to import.
            If None, imports all documents from list_documents().
    """
    importer = get_importer(source_type)
    importer.validate_config(config)
    processor = get_document_processor()

    if document_ids:
        docs_to_import = [{"id": did} for did in document_ids]
    else:
        all_docs = importer.list_documents(config)
        docs_to_import = all_docs

    total = len(docs_to_import)
    imported = 0
    failed = 0
    errors = []
    result_ids = []

    for doc_info in docs_to_import:
        ext_id = doc_info.get("id", doc_info.get("source_id", ""))
        try:
            imported_doc = importer.fetch_document(config, ext_id)

            ext = Path(imported_doc.filename).suffix.lower()
            if ext not in ALLOWED_EXTENSIONS:
                errors.append(f"{imported_doc.filename}: unsupported file type {ext}")
                failed += 1
                continue

            upload_path = UPLOAD_DIR / imported_doc.filename
            upload_path.parent.mkdir(exist_ok=True, parents=True)
            upload_path.write_bytes(imported_doc.content)

            document_id = processor.process_document(upload_path, imported_doc.filename)
            result_ids.append(document_id)
            imported += 1

        except Exception as e:
            errors.append(f"{ext_id}: {str(e)}")
            failed += 1

    return ImportResult(
        total_found=total,
        imported=imported,
        failed=failed,
        errors=errors,
        document_ids=result_ids,
    )
