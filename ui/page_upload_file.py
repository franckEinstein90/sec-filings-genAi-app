import json
import requests
import streamlit as st
from document_collections import get_existing_collections
from upload_process import prepare_upload_request

def page_upload_file():
    col1, col2 = st.columns(2)
    with col1:
        uploaded_file = st.file_uploader(
            "Upload a collective bargaining agreement", 
            type=['pdf'],
            help="Upload a PDF document to extract and process its content") 

        st.subheader("Processing Options")
        chunk_size = st.slider(
            "Select chunk size (in characters)", 100, 10000, 1000)

        chunk_overlap = st.slider(
            "Chunk overlap (in characters)", 
            min_value=100, 
            max_value=1000, 
            value=200,
            help="Overlap between chunks to ensure context is maintained")

        embedding_model = st.selectbox(
            "Embedding Model",
            ["text-embedding-ada-002", "text-embedding-3-small", "text-embedding-3-large"],
            index=0,
            help="OpenAI embedding model to use")

        batch_size = st.number_input(
            "Batch Size",
            min_value=1,
            max_value=100,
            value=10,
            step=1,
            help="Number of chunks to process in each batch")
    
    if uploaded_file is not None:
        post_request = prepare_upload_request(
            uploaded_file=uploaded_file,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap)
        
        with col2:
            st.subheader("Upload Request Details")
            st.json(post_request)
            file_content=uploaded_file.read()
            uploaded_file.seek(0)  # Reset file pointer to the beginning
            files={
                "file": (uploaded_file.name, uploaded_file, uploaded_file.type)
            }
            existing_collections = get_existing_collections()
            if existing_collections:  
                collection_options = {f"{collection['name']} (ID: {collection['id']})": collection 
                    for collection in existing_collections}
                selected_display = st.selectbox(
                    "Select a collection to associate with this document",
                    options=list(collection_options.keys()),
                    help="Select which collection to associate with your uploaded document")

            selected_collection = collection_options[selected_display] if existing_collections else None   
            data={
                "vectorization_params": json.dumps({
                    "chunk_size": chunk_size,
                    "chunk_overlap": chunk_overlap,
                    "embedding_model": embedding_model,
                    "batch_size": batch_size 
                }),
                "metadata": json.dumps({
                    "file_name": uploaded_file.name,
                    "file_type": uploaded_file.type,
                    "collection": selected_collection['id'] if selected_collection else None 
                })
            }
       
            if st.button("Ingest", type="primary", use_container_width=True):
                with st.spinner("Ingesting data..."):
                    st.info("Ingesting data... (This is a placeholder for actual ingestion logic)")
                    response = requests.post(
                        "http://localhost:5000/api/v1/documents", 
                        files=files,
                        data=data,
                        timeout=300  # 5 minutes timeout
                    )
                response_dict = response.json()
                try:
                    st.markdown(response_dict['results']['description'])
                    st.success("Data ingested successfully!")
                except KeyError:
                    st.error("Unexpected response format")
                    st.json(response.json())