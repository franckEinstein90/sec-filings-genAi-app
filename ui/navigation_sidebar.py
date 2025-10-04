import streamlit as st
from typing import Optional, Dict, Any

def navigation_sidebar(
        modules: Dict[str, Any],
        PAGES: Dict[str, Dict[str, str]],
        update_last_activity: Any,
        logger: Any) -> None:
    try:
        st.sidebar.title("Navigation")
        
        # Display module loading status if there are errors
        if modules['errors']:
            st.sidebar.error("⚠️ Some modules failed to load")
            with st.sidebar.expander("View Errors"):
                for error in modules['errors']:
                    st.write(f"• {error}")
        
        # Create navigation buttons
        for page_key, page_info in PAGES.items():
            # Disable certain buttons if required modules aren't loaded
            disabled = False
            if page_key in ["Manage Companies", "Manage Documents", "Query Documents"]:
                disabled = modules['ui'] is None
            
            button_label = f"{page_info['icon']} {page_info['label']}"
            
            if st.sidebar.button(
                button_label, 
                use_container_width=True,
                disabled=disabled,
                help="Module not available" if disabled else None
            ):
                st.session_state.current_page = page_key
                update_last_activity()  # Update activity on navigation
                logger.info(f"User navigated to page: {page_key}")
                
    except Exception as e:
        logger.error(f"Error creating navigation sidebar: {str(e)}")
        st.sidebar.error("Navigation error occurred")