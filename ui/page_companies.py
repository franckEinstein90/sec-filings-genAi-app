"""
Document Collections Management Interface

This module provides a Streamlit interface for managing document collections,
including creating new collections and viewing existing ones with proper
error handling and user feedback.

Date: 2025
"""

import streamlit as st
import logging
from typing import Dict, List, Any, Optional
from document_collections import get_existing_collections
from document_collections.create_collection import create_collection

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_collection_name(name: str) -> Optional[str]:
    if not name or not name.strip():
        return "Collection name cannot be empty"
    
    if len(name.strip()) < 1:
        return "Collection name must be at least 10 characters long"

    if len(name.strip()) > 100:
        return "Collection name must be less than 100 characters"
    
    return None

def handle_create_collection(collection_name: str) -> None:
    try:
        validation_error = validate_collection_name(collection_name)
        if validation_error:
            st.error(validation_error)
            return
        
        # Clean the input
        clean_name = collection_name.strip()
        
        with st.spinner("Creating collection..."):
            logger.info(f"Attempting to create collection: {clean_name}")
            result = create_collection(clean_name)
            
            if isinstance(result, dict) and "error" in result:
                error_msg = f"Failed to create collection: {result['error']}"
                logger.error(error_msg)
                st.error(error_msg)
            else:
                success_msg = f"Collection '{clean_name}' created successfully!"
                logger.info(success_msg)
                st.success(success_msg)
                
                # Trigger a rerun to refresh the existing collections list
                st.rerun()
                
    except Exception as e:
        error_msg = f"Unexpected error while creating collection: {str(e)}"
        logger.exception(error_msg)
        st.error(error_msg)

def get_collection_files(collection_id: str) -> List[Dict[str, Any]]:
    """
    Fetch files associated with a specific collection.
    
    Args:
        collection_id: The ID of the collection to fetch files for
        
    Returns:
        List of files or error dictionary
    """
    try:
        # Import the function to get files for a collection
        # Adjust this import based on your actual module structure
        from document_collections import get_collection_files as fetch_files
        
        logger.info(f"Fetching files for collection: {collection_id}")
        files = fetch_files(collection_id)
        return files if files else []
        
    except ImportError:
        # Fallback if the function doesn't exist yet
        logger.warning("get_collection_files function not found, using placeholder")
        return [{"error": "File listing functionality not yet implemented"}]
    except Exception as e:
        logger.exception(f"Error fetching files for collection {collection_id}: {str(e)}")
        return [{"error": f"Failed to fetch files: {str(e)}"}]

def handle_collection_edit(collection_id: str, collection_name: str) -> None:
    """
    Handle the collection editing process with a modal dialog.
    
    Args:
        collection_id: The ID of the collection to edit
        collection_name: The current name of the collection
    """
    try:
        # Import the update function - adjust based on your actual module structure
        from document_collections.update_collection import update_collection
        
        # Create a modal-like dialog using Streamlit
        st.subheader(f"Edit Collection: {collection_name}")
        
        with st.form(key=f"edit_collection_form_{collection_id}"):
            new_name = st.text_input(
                "Collection Name",
                value=collection_name,
                placeholder="Enter new collection name...",
                help="Update the collection name"
            )
            
            description = st.text_area(
                "Description (Optional)",
                placeholder="Enter collection description...",
                help="Add or update collection description"
            )
            
            # Form buttons
            col_form_actions = st.columns([1, 1, 1])
            
            with col_form_actions[0]:
                save_button = st.form_submit_button("💾 Save Changes", type="primary")
            
            with col_form_actions[1]:
                cancel_button = st.form_submit_button("❌ Cancel")
            
            if save_button and new_name.strip():
                validation_error = validate_collection_name(new_name)
                if validation_error:
                    st.error(validation_error)
                else:
                    with st.spinner("Updating collection..."):
                        try:
                            result = update_collection(collection_id, {
                                'name': new_name.strip(),
                                'description': description.strip() if description else None
                            })
                            
                            if isinstance(result, dict) and "error" in result:
                                st.error(f"Failed to update collection: {result['error']}")
                            else:
                                st.success(f"Collection updated successfully!")
                                # Clear the edit state
                                if f"edit_collection_{collection_id}" in st.session_state:
                                    del st.session_state[f"edit_collection_{collection_id}"]
                                st.rerun()
                                
                        except ImportError:
                            st.error("Collection update functionality not yet implemented")
                        except Exception as e:
                            st.error(f"Error updating collection: {str(e)}")
            
            elif cancel_button:
                # Clear the edit state
                if f"edit_collection_{collection_id}" in st.session_state:
                    del st.session_state[f"edit_collection_{collection_id}"]
                st.rerun()
                
    except Exception as e:
        logger.exception(f"Error in collection edit dialog: {str(e)}")
        st.error(f"Error displaying edit dialog: {str(e)}")

def handle_collection_delete(collection_id: str, collection_name: str) -> None:
    """
    Handle the collection deletion process with confirmation dialog.
    
    Args:
        collection_id: The ID of the collection to delete
        collection_name: The name of the collection to delete
    """
    try:
        # Import the delete function - adjust based on your actual module structure
        from document_collections.delete_collection import delete_collection
        
        st.subheader(f"Delete Collection: {collection_name}")
        st.warning("⚠️ This action cannot be undone!")
        st.write(f"Are you sure you want to delete the collection **'{collection_name}'**?")
        st.write("This will permanently remove the collection and all its associated files.")
        
        with st.form(key=f"delete_collection_form_{collection_id}"):
            # Confirmation checkbox
            confirm_delete = st.checkbox(
                f"I understand that this will permanently delete '{collection_name}' and all its files",
                key=f"confirm_delete_{collection_id}"
            )
            
            # Form buttons
            col_delete_actions = st.columns([1, 1, 1])
            
            with col_delete_actions[0]:
                delete_button = st.form_submit_button(
                    "🗑️ Delete Collection", 
                    type="secondary",
                    disabled=not confirm_delete
                )
            
            with col_delete_actions[1]:
                cancel_button = st.form_submit_button("❌ Cancel")
            
            if delete_button and confirm_delete:
                with st.spinner("Deleting collection..."):
                    try:
                        result = delete_collection(collection_id)
                        
                        if isinstance(result, dict) and "error" in result:
                            st.error(f"Failed to delete collection: {result['error']}")
                        else:
                            st.success(f"Collection '{collection_name}' deleted successfully!")
                            # Clear the delete state
                            if f"delete_collection_{collection_id}" in st.session_state:
                                del st.session_state[f"delete_collection_{collection_id}"]
                            st.rerun()
                            
                    except ImportError:
                        st.error("Collection delete functionality not yet implemented")
                    except Exception as e:
                        st.error(f"Error deleting collection: {str(e)}")
            
            elif cancel_button:
                # Clear the delete state
                if f"delete_collection_{collection_id}" in st.session_state:
                    del st.session_state[f"delete_collection_{collection_id}"]
                st.rerun()
                
    except Exception as e:
        logger.exception(f"Error in collection delete dialog: {str(e)}")
        st.error(f"Error displaying delete dialog: {str(e)}")
    """
    Display files within a collection container.
    
    Args:
        files: List of file dictionaries
    """
    if not files:
        st.info("No files found in this collection.")
        return
    
    # Check if there's an error in the files response
    if len(files) == 1 and isinstance(files[0], dict) and "error" in files[0]:
        st.error(files[0]["error"])
        return
    
    st.write(f"**Files ({len(files)}):**")
    
    for file in files:
        if isinstance(file, dict):
            # Create a more detailed file display
            col_file_icon, col_file_info = st.columns([1, 10])
            
            with col_file_icon:
                # Use different icons based on file type if available
                file_type = file.get('type', 'unknown')
                if file_type.lower() in ['pdf']:
                    st.write("📄")
                elif file_type.lower() in ['doc', 'docx']:
                    st.write("📝")
                elif file_type.lower() in ['txt']:
                    st.write("📃")
                else:
                    st.write("📋")
            
            with col_file_info:
                file_name = file.get('name', file.get('filename', 'Unknown'))
                file_size = file.get('size', 'Unknown size')
                upload_date = file.get('upload_date', file.get('created_at', 'Unknown date'))
                
                st.write(f"**{file_name}**")
                
                # Additional file metadata in smaller text
                metadata_parts = []
                if file_size != 'Unknown size':
                    if isinstance(file_size, (int, float)):
                        # Convert bytes to human readable format
                        if file_size < 1024:
                            size_str = f"{file_size} B"
                        elif file_size < 1024 * 1024:
                            size_str = f"{file_size/1024:.1f} KB"
                        else:
                            size_str = f"{file_size/(1024*1024):.1f} MB"
                        metadata_parts.append(size_str)
                    else:
                        metadata_parts.append(str(file_size))
                
                if upload_date != 'Unknown date':
                    metadata_parts.append(f"Added: {upload_date}")
                
                if metadata_parts:
                    st.caption(" | ".join(metadata_parts))
                
                st.divider()
        else:
            # Fallback for simple string file names
            st.write(f"• {file}")

def display_existing_collections() -> None:
    """
    Display the list of existing collections as collapsible containers.
    Each container shows files when expanded, with accordion-style behavior.
    """
    try:
        with st.spinner("Loading collections..."):
            existing_collections = get_existing_collections()
            
        if isinstance(existing_collections, dict) and 'error' in existing_collections:
            error_msg = f"Failed to fetch existing collections: {existing_collections['error']}"
            logger.error(error_msg)
            st.error(error_msg)
            return
        
        if not existing_collections:
            st.info("No existing collections found.")
            return
        
        st.write(f"Found {len(existing_collections)} collection(s):")
        
        # Create expander containers for each collection
        # Only one can be open at a time (accordion behavior)
        for collection in existing_collections:
            collection_name = collection.get('name', str(collection)) if isinstance(collection, dict) else str(collection)
            collection_id = collection.get('id', collection.get('_id', collection_name)) if isinstance(collection, dict) else collection_name
            
            # Create expander with collection name and file count placeholder
            with st.expander(f"📁 {collection_name}", expanded=False):
                # When expanded, fetch and display files
                with st.spinner(f"Loading files for {collection_name}..."):
                    files = get_collection_files(collection_id)
                
                #display_collection_files(files)
                
                # Add action buttons for each collection
                col_actions = st.columns([4, 2, 2])
                with col_actions[1]:
                    if st.button(f"⚙️ Edit Collection", key=f"settings_{collection_id}"):
                        # Store the collection to edit in session state
                        st.session_state[f"edit_collection_{collection_id}"] = {
                            'id': collection_id,
                            'name': collection_name,
                            'show_dialog': True
                        }
                        st.rerun()
                
                with col_actions[2]:
                    if st.button(f"🗑️ Delete", key=f"delete_{collection_id}", type="secondary"):
                        st.session_state[f"delete_collection_{collection_id}"] = {
                            'id': collection_id,
                            'name': collection_name,
                            'show_dialog': True
                        }
                        st.rerun()
                
    except Exception as e:
        error_msg = f"Unexpected error while fetching collections: {str(e)}"
        logger.exception(error_msg)
        st.error(error_msg)

def page_companies() -> None:
    try:
        active_edit_dialog = None
        active_delete_dialog = None
        
        # Check for edit dialogs
        for key in st.session_state.keys():
            if key.startswith("edit_collection_") and st.session_state[key].get('show_dialog'):
                active_edit_dialog = st.session_state[key]
                break
        
        # Check for delete dialogs
        for key in st.session_state.keys():
            if key.startswith("delete_collection_") and st.session_state[key].get('show_dialog'):
                active_delete_dialog = st.session_state[key]
                break
        
        # If there's an active dialog, show it instead of the main interface
        if active_edit_dialog:
            with st.container():
                st.markdown("---")
                handle_collection_edit(active_edit_dialog['id'], active_edit_dialog['name'])
                st.markdown("---")
            return
        
        if active_delete_dialog:
            with st.container():
                st.markdown("---")
                handle_collection_delete(active_delete_dialog['id'], active_delete_dialog['name'])
                st.markdown("---")
            return
        
        # Create two columns with appropriate spacing using gap parameter
        col1, col2 = st.columns([1, 1], gap="large")
        
        # Left column: Create new collection
        with col1:
            with st.form(key="create_collection_form", clear_on_submit=True):
                new_collection_name = st.text_input(
                    "Company Name",
                    placeholder="Enter collection name...",
                    help="Name must be 2-100 characters long"
                )
                
                create_button = st.form_submit_button(
                    "Create company",
                    use_container_width=True,
                    type="primary"
                )
                
                if create_button and new_collection_name:
                    handle_create_collection(new_collection_name)
        
        # Right column: Display existing companies
        with col2:
            if st.button("🔄 Refresh", help="Refresh the companies list"):
                st.rerun()
            display_existing_collections()
            
    except Exception as e:
        error_msg = f"Critical error in page_manage_collections: {str(e)}"
        logger.exception(error_msg)
        st.error("An unexpected error occurred. Please refresh the page and try again.")
        st.error(error_msg)


# Entry point for testing
if __name__ == "__main__":
    page_companies()