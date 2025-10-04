import streamlit as st
import requests
from typing import List, Dict, Optional, Any

from document_library import get_document_library_index

def get_all_documents_with_id(documents_by_collection: Dict[str, List[Dict]]) -> List[Dict[str, Any]]:
    """
    Extract all documents with their IDs and names from the collection dictionary.
    
    Args:
        documents_by_collection: Dictionary mapping collection names to document lists
        
    Returns:
        List of dictionaries containing document id and name
        
    Raises:
        ValueError: If documents_by_collection is invalid
    """
    if not isinstance(documents_by_collection, dict):
        raise ValueError("documents_by_collection must be a dictionary")
    
    all_documents_with_id = []
    try:
        for collection_name, documents in documents_by_collection.items():
            if not isinstance(documents, list):
                st.warning(f"Collection '{collection_name}' contains invalid data (not a list)")
                continue
                
            for doc in documents:
                if not isinstance(doc, dict):
                    st.warning(f"Invalid document format in collection '{collection_name}'")
                    continue
                    
                if "id" not in doc or "filename" not in doc:
                    st.warning(f"Document missing required fields in collection '{collection_name}'")
                    continue
                    
                all_documents_with_id.append({
                    "id": doc["id"],
                    "name": doc["filename"],
                    "description": doc.get("description", "")
                })
    except Exception as e:
        st.error(f"Error processing documents: {str(e)}")
        return []
        
    return all_documents_with_id

def filter_documents_by_collection(
    documents_by_collection: Dict[str, List[Dict]], 
    selected_collection: str,
    all_documents_with_id: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Filter documents based on selected collection.
    
    Args:
        documents_by_collection: Dictionary mapping collection names to document lists
        selected_collection: Name of the selected collection or "All Collections"
        all_documents_with_id: List of all documents with id and name
        
    Returns:
        List of filtered documents
    """
    if selected_collection == "All Collections":
        return all_documents_with_id
    
    try:
        collection_documents = documents_by_collection.get(selected_collection)
        if collection_documents is None:
            st.error(f"Collection '{selected_collection}' not found")
            return []
            
        filtered_documents = []
        for doc in collection_documents:
            if not isinstance(doc, dict) or "id" not in doc or "filename" not in doc:
                continue
            filtered_documents.append({
                "id": doc["id"], 
                "name": doc["filename"],
                "description": doc.get("description", "")
            })
        return filtered_documents
        
    except Exception as e:
        st.error(f"Error filtering documents: {str(e)}")
        return []

def render_collection_selector(collections: List[str]) -> str:
    """
    Render the collection selection dropdown.
    
    Args:
        collections: List of available collection names
        
    Returns:
        Selected collection name
    """
    try:
        selected_collection = st.selectbox(
            "Select a collection to filter by:",
            ["All Collections"] + collections,
            key="collection_filter"
        )
        return selected_collection
    except Exception as e:
        st.error(f"Error rendering collection selector: {str(e)}")
        return "All Collections"

def render_document_selector(filtered_documents: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Render the document selection dropdown.
    
    Args:
        filtered_documents: List of documents to choose from
        
    Returns:
        Selected document dictionary or None if no documents available
    """
    if not filtered_documents:
        st.warning("No documents available in the selected collection.")
        return None
    
    try:
        selected_idx = st.selectbox(
            "Select a document to query", 
            range(len(filtered_documents)), 
            format_func=lambda i: filtered_documents[i]["name"]
        )
        return filtered_documents[selected_idx]
    except (IndexError, KeyError) as e:
        st.error(f"Error selecting document: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Unexpected error in document selector: {str(e)}")
        return None

def query_document_api(document: Dict[str, Any], prompt: str, api_url: str = "http://localhost:5000/query_collective_bargaining_agreement", timeout: int = 60) -> Optional[str]:
    """
    Send a query to the document API and return the response.
    
    Args:
        document: Dictionary containing document information
        prompt: User's query/prompt
        api_url: API endpoint URL
        timeout: Request timeout in seconds
        
    Returns:
        API response text or None if failed
    """
    if not document or not prompt.strip():
        st.error("Document and prompt are required for querying.")
        return None
    
    try:
        payload = {
            "document": document,
            "prompt": prompt
        }
        
        with st.spinner("Querying document..."):
            response = requests.post(
                api_url,
                json=payload,
                timeout=timeout
            )
            response.raise_for_status()
            
            response_data = response.json()
            if "answer" not in response_data:
                st.error("Invalid response format from API")
                return None
                
            return response_data["answer"]["content"]
            
    except requests.exceptions.Timeout:
        st.error(f"Request timed out after {timeout} seconds. Please try again.")
        return None
    except requests.exceptions.ConnectionError:
        st.error("Unable to connect to the document query service. Please check if the service is running.")
        return None
    except requests.exceptions.HTTPError as e:
        st.error(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {str(e)}")
        return None
    except ValueError as e:
        st.error(f"Invalid JSON response from API: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Unexpected error during API call: {str(e)}")
        return None

def render_response(response: str) -> None:
    """
    Render the API response in a scrollable container.
    
    Args:
        response: The response text to display
    """
    try:
        st.subheader("Response:")
        # Escape HTML characters to prevent XSS
        escaped_response = (response.replace("&", "&amp;")
                          .replace("<", "&lt;")
                          .replace(">", "&gt;")
                          .replace('"', "&quot;")
                          .replace("'", "&#x27;"))
        
        st.markdown(f'''
        <div style="max-height: 70vh; min-height: 70vh; overflow-y: auto; padding: 8px; border: 1px solid #ddd; background: #fafafa;">
            {escaped_response}
        </div>
        ''', unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Error displaying response: {str(e)}")

def page_query_documents():
    """
    Main function to render the document query page.
    """
    st.header("Query Documents")
    
    try:
        # Get document library index
        documents_by_collection = get_document_library_index()
        if not documents_by_collection:
            st.warning("No documents found in the library.")
            return
            
    except Exception as e:
        st.error(f"Failed to load document library: {str(e)}")
        return
    
    # Extract all documents with IDs
    all_documents_with_id = get_all_documents_with_id(documents_by_collection)
    if not all_documents_with_id:
        st.warning("No valid documents found.")
        return
    
    # Create two columns for layout
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Render collection selector
        collections = list(documents_by_collection.keys())
        selected_collection = render_collection_selector(collections)
        
        # Filter documents based on selection
        filtered_documents = filter_documents_by_collection(
            documents_by_collection, 
            selected_collection, 
            all_documents_with_id
        )
        #description = documents_by_collection
        # Render document selector
        selected_document = render_document_selector(filtered_documents)
        if "description" in selected_document and len(selected_document["description"]) > 0:
            with st.expander("Document Description"):
                st.markdown(f"**Description:** {selected_document['description']}")
        # Get user prompt
        user_prompt = st.text_area("Enter your prompt/question for this document:")
        
        # Query button and processing
        if st.button("Send Query", type="primary"):
            if selected_document is None:
                st.error("Please select a document before querying.")
            elif not user_prompt.strip():
                st.error("Please enter a prompt/question before querying.")
            else:
                # Query the API
                response = query_document_api(selected_document, user_prompt)
                
                if response:
                    with col2:
                        render_response(response)