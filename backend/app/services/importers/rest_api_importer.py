import requests
from typing import List

from .base import BaseImporter, ImportedDocument


class RestApiImporter(BaseImporter):
    """Imports documents from an external REST API endpoint.

    Expected API contract:
    - GET {base_url}{list_endpoint} -> [{"id": "...", "filename": "...", ...}, ...]
    - GET {base_url}{download_endpoint_template} -> file bytes
    """

    @property
    def source_type(self) -> str:
        return "rest_api"

    @property
    def display_name(self) -> str:
        return "REST API"

    @property
    def config_schema(self) -> dict:
        return {
            "base_url": {
                "type": "string",
                "required": True,
                "description": "Base URL of the external API (e.g., https://api.example.com/v1)",
            },
            "api_key": {
                "type": "string",
                "required": False,
                "description": "API key for authentication (sent as Authorization: Bearer header)",
            },
            "list_endpoint": {
                "type": "string",
                "required": False,
                "description": "Endpoint path for listing documents (default: /documents)",
                "default": "/documents",
            },
            "download_endpoint_template": {
                "type": "string",
                "required": False,
                "description": "Endpoint template for downloading (default: /documents/{id}/download)",
                "default": "/documents/{id}/download",
            },
        }

    def validate_config(self, config: dict) -> bool:
        if not config.get("base_url"):
            raise ValueError("base_url is required")
        base_url = config["base_url"].rstrip("/")
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must start with http:// or https://")
        return True

    def _get_headers(self, config: dict) -> dict:
        headers = {"Accept": "application/json"}
        if config.get("api_key"):
            headers["Authorization"] = f"Bearer {config['api_key']}"
        return headers

    def list_documents(self, config: dict) -> List[dict]:
        self.validate_config(config)
        base_url = config["base_url"].rstrip("/")
        list_endpoint = config.get("list_endpoint", "/documents")

        response = requests.get(
            f"{base_url}{list_endpoint}",
            headers=self._get_headers(config),
            timeout=30,
        )
        response.raise_for_status()

        data = response.json()
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and "documents" in data:
            return data["documents"]
        else:
            raise ValueError("Unexpected response format: expected list or dict with 'documents' key")

    def fetch_document(self, config: dict, document_id: str) -> ImportedDocument:
        self.validate_config(config)
        base_url = config["base_url"].rstrip("/")
        template = config.get("download_endpoint_template", "/documents/{id}/download")
        download_url = f"{base_url}{template.format(id=document_id)}"

        response = requests.get(
            download_url,
            headers=self._get_headers(config),
            timeout=60,
        )
        response.raise_for_status()

        # Try to extract filename from Content-Disposition header
        filename = None
        cd = response.headers.get("Content-Disposition", "")
        if "filename=" in cd:
            filename = cd.split("filename=")[-1].strip('"').strip("'")

        if not filename:
            filename = f"imported_{document_id}.pdf"

        return ImportedDocument(
            filename=filename,
            content=response.content,
            source_id=document_id,
            source_name="REST API",
            metadata={"source_url": download_url},
        )
