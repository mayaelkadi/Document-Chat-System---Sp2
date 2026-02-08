from abc import ABC, abstractmethod
from typing import List
from dataclasses import dataclass, field


@dataclass
class ImportedDocument:
    """Represents a document fetched from an external source."""
    filename: str
    content: bytes
    source_id: str
    source_name: str
    metadata: dict = field(default_factory=dict)


@dataclass
class ImportResult:
    """Result of an import operation."""
    total_found: int
    imported: int
    failed: int
    errors: List[str]
    document_ids: List[str]


class BaseImporter(ABC):
    """Abstract base class for document importers.

    To create a new importer:
    1. Subclass BaseImporter
    2. Implement validate_config(), list_documents(), and fetch_document()
    3. Register it in the registry via register_importer()
    """

    @abstractmethod
    def validate_config(self, config: dict) -> bool:
        """Validate the source-specific configuration.
        Raise ValueError with a descriptive message if invalid.
        """
        pass

    @abstractmethod
    def list_documents(self, config: dict) -> List[dict]:
        """List available documents from the external source.
        Returns list of dicts with at least: {"id": str, "filename": str}
        """
        pass

    @abstractmethod
    def fetch_document(self, config: dict, document_id: str) -> ImportedDocument:
        """Fetch a single document from the external source."""
        pass

    @property
    @abstractmethod
    def source_type(self) -> str:
        """Unique identifier for this importer type."""
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable name for this importer."""
        pass

    @property
    @abstractmethod
    def config_schema(self) -> dict:
        """JSON-schema-like dict describing required configuration fields."""
        pass
