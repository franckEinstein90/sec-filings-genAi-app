import logging
import requests
import os

def get_existing_collections():
    try:
        document_library_endpoint = os.getenv("DOCUMENT_LIBRARY_API_ENDPOINT", None)
        get_response = requests.get(
            f"{document_library_endpoint}/collections",
            timeout=10
        )
        get_response.raise_for_status()
        response = get_response.json()
        return response['collections'] if 'collections' in response else []
    except Exception as e:
        logging.error(f"Failed to fetch existing collections: {e}")
        return {"error": str(e)}