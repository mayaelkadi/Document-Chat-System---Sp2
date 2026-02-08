from typing import Dict, Type
from .base import BaseImporter
from .rest_api_importer import RestApiImporter

# Registry: maps source_type string to importer class
IMPORTER_REGISTRY: Dict[str, Type[BaseImporter]] = {}


def register_importer(importer_class: Type[BaseImporter]):
    """Register an importer class in the global registry."""
    instance = importer_class()
    IMPORTER_REGISTRY[instance.source_type] = importer_class


def get_importer(source_type: str) -> BaseImporter:
    """Get an importer instance by source type."""
    cls = IMPORTER_REGISTRY.get(source_type)
    if cls is None:
        available = ", ".join(IMPORTER_REGISTRY.keys())
        raise ValueError(f"Unknown importer type: '{source_type}'. Available: {available}")
    return cls()


def list_importers() -> list:
    """List all registered importers with their metadata."""
    result = []
    for source_type, cls in IMPORTER_REGISTRY.items():
        instance = cls()
        result.append({
            "source_type": instance.source_type,
            "display_name": instance.display_name,
            "config_schema": instance.config_schema,
        })
    return result


# Auto-register built-in importers
register_importer(RestApiImporter)
