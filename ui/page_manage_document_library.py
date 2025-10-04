import streamlit as st
import pandas as pd
from document_library import get_document_library_index
from utils import truncate_text, format_date



def page_manage_document_library():
    st.header("📚 Manage Document Library")
    
    # Initialize session state for dialog management
    if 'editing_doc' not in st.session_state:
        st.session_state.editing_doc = {}
    if 'confirm_delete' not in st.session_state:
        st.session_state.confirm_delete = {}
    
    try:
        library_documents = get_document_library_index()
        
        # Check if library is empty
        if not library_documents:
            st.info("No documents found in the library.")
            return
        
        # Extract document data more efficiently
        documents_data = []
        for key, docs in library_documents.items():
            for doc in docs:
                documents_data.append({
                    'Name': doc.get('filename', 'Unknown'),
                    'Created Date': format_date(doc.get('created_at', '')),
                    'Description': truncate_text(doc.get('description', ''), 50),
                    'Full Description': doc.get('description', ''),  # Keep full description for tooltip/expansion
                    'Category': key  # Add category information
                })
        
        if not documents_data:
            st.info("No documents found in the library.")
            return
        
        # Create DataFrame
        df = pd.DataFrame(documents_data)
        
        # Display summary statistics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Documents", len(df))
        with col2:
            st.metric("Categories", len(library_documents.keys()))
        with col3:
            if 'Created Date' in df.columns:
                recent_docs = df[df['Created Date'].str.contains('2024|2025', na=False)]
                st.metric("Recent Documents", len(recent_docs))
        
        st.divider()
        
        # Add filters
        st.subheader("📋 Document Table")
        
        # Category filter
        if 'Category' in df.columns:
            categories = ['All'] + sorted(df['Category'].unique().tolist())
            selected_category = st.selectbox("Filter by Category:", categories)
            
            if selected_category != 'All':
                df_filtered = df[df['Category'] == selected_category].copy()
            else:
                df_filtered = df.copy()
        else:
            df_filtered = df.copy()
        
        # Search functionality
        search_term = st.text_input("🔍 Search documents:", placeholder="Search by name or description...")
        if search_term:
            mask = (
                df_filtered['Name'].str.contains(search_term, case=False, na=False) |
                df_filtered['Full Description'].str.contains(search_term, case=False, na=False)
            )
            df_filtered = df_filtered[mask]
        
        # Display the filtered data
        if df_filtered.empty:
            st.warning("No documents match your filters.")
        else:
            # Display documents with action buttons
            st.write(f"Showing {len(df_filtered)} document(s)")
            
            # Create container for the table with buttons
            for idx, row in df_filtered.iterrows():
                with st.container():
                    col1, col2, col3, col4, col5, col6 = st.columns([3, 2, 4, 1, 1, 1])
                    
                    with col1:
                        st.write(f"**{row['Name']}**")
                    
                    with col2:
                        st.write(row['Created Date'])
                    
                    with col3:
                        st.write(row['Description'])
                    
                    with col4:
                        st.write(f"*{row['Category']}*")
                    
                    with col5:
                        if st.button("✏️ Edit", key=f"edit_{idx}", help="Edit document"):
                            st.session_state[f'editing_doc_{idx}'] = True
                            st.rerun()
                    
                    with col6:
                        if st.button("🗑️ Delete", key=f"delete_{idx}", help="Delete document", type="secondary"):
                            st.session_state[f'confirm_delete_{idx}'] = True
                            st.rerun()
                
                # Handle edit dialog
                if st.session_state.get(f'editing_doc_{idx}', False):
                    with st.expander(f"✏️ Editing: {row['Name']}", expanded=True):
                        edit_form_key = f"edit_form_{idx}"
                        with st.form(edit_form_key):
                            st.write("**Edit Document Details**")
                            
                            new_name = st.text_input("Document Name:", value=row['Name'])
                            new_description = st.text_area("Description:", value=row['Full Description'], height=100)
                            new_category = st.text_input("Category:", value=row['Category'])
                            
                            col_save, col_cancel = st.columns(2)
                            with col_save:
                                if st.form_submit_button("💾 Save Changes", type="primary"):
                                    # Here you would call your update function
                                    # update_document(original_name=row['Name'], new_name=new_name, 
                                    #                new_description=new_description, new_category=new_category)
                                    st.success(f"Document '{new_name}' updated successfully!")
                                    st.session_state[f'editing_doc_{idx}'] = False
                                    st.rerun()
                            
                            with col_cancel:
                                if st.form_submit_button("❌ Cancel"):
                                    st.session_state[f'editing_doc_{idx}'] = False
                                    st.rerun()
                
                # Handle delete confirmation
                if st.session_state.get(f'confirm_delete_{idx}', False):
                    with st.expander(f"🗑️ Delete Confirmation: {row['Name']}", expanded=True):
                        st.warning(f"Are you sure you want to delete **{row['Name']}**?")
                        st.write("This action cannot be undone.")
                        
                        col_confirm, col_cancel = st.columns(2)
                        with col_confirm:
                            if st.button("🗑️ Yes, Delete", key=f"confirm_delete_yes_{idx}", type="primary"):
                                # Here you would call your delete function
                                # delete_document(filename=row['Name'], category=row['Category'])
                                st.success(f"Document '{row['Name']}' deleted successfully!")
                                st.session_state[f'confirm_delete_{idx}'] = False
                                st.rerun()
                        
                        with col_cancel:
                            if st.button("❌ Cancel", key=f"confirm_delete_no_{idx}"):
                                st.session_state[f'confirm_delete_{idx}'] = False
                                st.rerun()
                
                st.divider()
            
            # Show full descriptions in an expander (optional - can be removed if not needed with the new row-based approach)
            if st.checkbox("Show full descriptions in summary"):
                st.subheader("📋 Full Descriptions Summary")
                for idx, row in df_filtered.iterrows():
                    with st.expander(f"📄 {row['Name']}"):
                        st.write(f"**Category:** {row['Category']}")
                        st.write(f"**Created:** {row['Created Date']}")
                        st.write(f"**Full Description:** {row['Full Description']}")
    
    except Exception as e:
        st.error(f"Error loading document library: {str(e)}")
        st.info("Please check your document library configuration.")

# Helper functions to implement - you'll need to add these based on your backend
def update_document(original_name, new_name, new_description, new_category):
    """
    Update document in the library.
    Implement this function based on your document_library module.
    """
    # Example implementation:
    # from document_library import update_document_in_library
    # update_document_in_library(original_name, new_name, new_description, new_category)
    pass

def delete_document(filename, category):
    """
    Delete document from the library.
    Implement this function based on your document_library module.
    """
    # Example implementation:
    # from document_library import delete_document_from_library
    # delete_document_from_library(filename, category)
    pass
    