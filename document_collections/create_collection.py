import os
import requests
import logging

def create_collection(collection_name):
    try:
        document_library_endpoint = os.getenv("DOCUMENT_LIBRARY_API_ENDPOINT", None)
        create_response = requests.post(
            f"{document_library_endpoint}/collections/create",
            json={"name": collection_name},
            timeout=10
        )
        create_response.raise_for_status()
        return create_response.json()
    except Exception as e:
        logging.error(f"Failed to create collection: {e}")
        return {"error": str(e)}
