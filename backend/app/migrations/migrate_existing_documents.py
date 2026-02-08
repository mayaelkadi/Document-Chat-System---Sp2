"""
Migration script to migrate existing documents to the new project-based system
Run this once after upgrading to the project-based system
"""
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.models.database import SessionLocal, init_db
from app.models.tables import User, Project, ProjectMember, ProjectMemberRole, Document, DocumentStatus
from app.services.document_processor import get_document_processor
from datetime import datetime
import uuid


def migrate_documents():
    """
    Migrate existing documents to the project-based system:
    1. Create a default "Guest" user
    2. Create a "Default Project" for that user
    3. Scan uploads directory for existing files
    4. Create database records for those files
    5. Update ChromaDB metadata to include project_id
    """
    print("=" * 50)
    print("Starting migration...")
    print("=" * 50)

    # Initialize database
    init_db()
    db = SessionLocal()

    try:
        # Step 1: Get or create Guest user
        print("\n[1/5] Creating/fetching Guest user...")
        guest_user = db.query(User).filter(User.username == "Guest").first()
        if not guest_user:
            guest_user = User(username="Guest")
            db.add(guest_user)
            db.commit()
            db.refresh(guest_user)
            print(f"   ✓ Created Guest user (ID: {guest_user.id})")
        else:
            print(f"   ✓ Guest user already exists (ID: {guest_user.id})")

        # Step 2: Get or create Default Project
        print("\n[2/5] Creating/fetching Default Project...")
        default_project = db.query(Project).filter(
            Project.name == "Default Project",
            Project.created_by == guest_user.id
        ).first()

        if not default_project:
            default_project = Project(
                name="Default Project",
                description="Default project for migrated documents",
                created_by=guest_user.id
            )
            db.add(default_project)
            db.flush()

            # Add guest as owner
            member = ProjectMember(
                project_id=default_project.id,
                user_id=guest_user.id,
                role=ProjectMemberRole.OWNER
            )
            db.add(member)
            db.commit()
            db.refresh(default_project)
            print(f"   ✓ Created Default Project (ID: {default_project.id})")
        else:
            print(f"   ✓ Default Project already exists (ID: {default_project.id})")

        # Step 3: Scan uploads directory
        print("\n[3/5] Scanning uploads directory...")
        uploads_dir = Path(__file__).parent.parent.parent / "uploads"
        if not uploads_dir.exists():
            print("   ⚠ No uploads directory found, creating one...")
            uploads_dir.mkdir(parents=True)
            print("   ✓ No files to migrate")
            return

        files = list(uploads_dir.glob("*.*"))
        print(f"   ✓ Found {len(files)} files")

        # Step 4: Get existing documents from ChromaDB
        print("\n[4/5] Checking existing documents in ChromaDB...")
        processor = get_document_processor()

        # Get all existing documents from ChromaDB
        try:
            all_results = processor.collection.get(include=["metadatas"])
            existing_doc_ids = set()
            if all_results and all_results.get('metadatas'):
                for meta in all_results['metadatas']:
                    doc_id = meta.get('document_id')
                    if doc_id:
                        existing_doc_ids.add(doc_id)
            print(f"   ✓ Found {len(existing_doc_ids)} documents in ChromaDB")
        except Exception as e:
            print(f"   ⚠ Error reading ChromaDB: {e}")
            existing_doc_ids = set()

        # Step 5: Migrate documents
        print("\n[5/5] Migrating documents...")
        migrated_count = 0
        skipped_count = 0

        for file_path in files:
            # Check if already in database
            existing_doc = db.query(Document).filter(
                Document.file_path == str(file_path)
            ).first()

            if existing_doc:
                print(f"   ⊘ Skipped {file_path.name} (already in database)")
                skipped_count += 1
                continue

            # Extract file info
            file_ext = file_path.suffix.lower()
            if file_ext not in ['.pdf', '.doc', '.docx']:
                print(f"   ⊘ Skipped {file_path.name} (unsupported format)")
                skipped_count += 1
                continue

            # Check if this document exists in ChromaDB
            # Try to extract document_id from filename (if it follows UUID pattern)
            doc_id_from_filename = None
            try:
                # Check if filename starts with UUID pattern
                parts = file_path.stem.split('_', 1)
                if len(parts[0]) == 36:  # UUID length
                    doc_id_from_filename = parts[0]
            except:
                pass

            # Determine document_id
            if doc_id_from_filename and doc_id_from_filename in existing_doc_ids:
                document_id = doc_id_from_filename
                print(f"   ↻ Linking {file_path.name} (found in ChromaDB)")
            else:
                # Document not in ChromaDB, skip for now
                # (it would need reprocessing which is expensive)
                print(f"   ⊘ Skipped {file_path.name} (not in ChromaDB, would need reprocessing)")
                skipped_count += 1
                continue

            # Create database record
            doc = Document(
                document_id=document_id,
                project_id=default_project.id,
                filename=file_path.name,
                file_path=str(file_path),
                file_type=file_ext[1:],  # Remove dot
                file_size=file_path.stat().st_size if file_path.exists() else 0,
                status=DocumentStatus.COMPLETED,
                chunk_count=processor.get_document_chunk_count(document_id),
                upload_date=datetime.fromtimestamp(file_path.stat().st_mtime) if file_path.exists() else datetime.utcnow()
            )
            db.add(doc)

            # Update ChromaDB metadata to include project_id
            try:
                # Get all chunks for this document
                results = processor.collection.get(
                    where={"document_id": document_id},
                    include=["metadatas"]
                )

                if results and results['ids']:
                    # Update each chunk's metadata
                    for chunk_id, meta in zip(results['ids'], results['metadatas']):
                        if 'project_id' not in meta:
                            meta['project_id'] = default_project.id
                            processor.collection.update(
                                ids=[chunk_id],
                                metadatas=[meta]
                            )

                    print(f"   ✓ Migrated {file_path.name} ({len(results['ids'])} chunks)")
                    migrated_count += 1
            except Exception as e:
                print(f"   ✗ Failed to update ChromaDB for {file_path.name}: {e}")
                continue

        db.commit()

        # Summary
        print("\n" + "=" * 50)
        print("Migration completed!")
        print("=" * 50)
        print(f"  Migrated: {migrated_count} documents")
        print(f"  Skipped:  {skipped_count} documents")
        print(f"  Guest user ID: {guest_user.id}")
        print(f"  Default project ID: {default_project.id}")
        print("=" * 50)
        print("\nYou can now login as 'Guest' to access the migrated documents.")

    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    migrate_documents()
