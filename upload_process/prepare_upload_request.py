import streamlit as st
import tempfile

def prepare_upload_request(uploaded_file, chunk_size, chunk_overlap):
    st.info(f"**file:** {uploaded_file.name} | **Size** {uploaded_file.size} bytes")
    file_type = uploaded_file.type
    try:
        suffix = ".txt"
        if file_type == "application/pdf":
            suffix = ".pdf"

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_file_path = temp_file.name

        request = {
            "file_path": temp_file_path,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap,
        }
        return request
    except Exception as e:
        st.error(f"Error processing file: {e}")
        temp_file_path = None
