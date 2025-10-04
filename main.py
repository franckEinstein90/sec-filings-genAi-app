#!/usr/bin/env python3
"""
UI for uploading and querying edgar filings for financial analysis and collective bargaining agreement documents. It supports:
- Document collection management
- File upload and processing
- Document library management
- Advanced document querying and search


Error Handling Strategy:
- Graceful degradation for missing modules
- User-friendly error messages
- Automatic recovery attempts
- Session state protection
"""

import sys
import logging
import traceback
import time
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

import streamlit as st

from ui import login_screen, navigation_sidebar

# Configure logging for error tracking
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Application constants
APP_TITLE = "Collective Bargaining Agreements Ingester"
DEFAULT_PAGE = "Manage Collections"
PAGES = {
    "Portfolio": {"icon": "💼", "label": "Portfolio"},
    "Manage Companies": {"icon": "📚", "label": "Companies"},
    "Manage Documents": {"icon": "📄", "label": "Documents"},
    "Upload File": {"icon": "📤", "label": "Upload"},
    "Query Documents": {"icon": "🔍", "label": "Query"},
    "About": {"icon": "ℹ️", "label": "About"}
}

# Authentication constants
USER_ID = "fbinard"
USER_NAME = "F. Binard"
USER_PASSWORD = "ggg"
SESSION_TIMEOUT_SECONDS = 30  # Modifiable timeout duration

def initialize_auth_session_state() -> None:
    """Initialize authentication-related session state variables."""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if 'last_activity' not in st.session_state:
        st.session_state.last_activity = time.time()
    
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    
    if 'user_name' not in st.session_state:
        st.session_state.user_name = None
    
    if 'show_settings' not in st.session_state:
        st.session_state.show_settings = False

def check_session_timeout() -> bool:
    """
    Check if the session has timed out based on last activity.
    
    Returns:
        bool: True if session is still valid, False if timed out
    """
    if not st.session_state.authenticated:
        return False
    
    current_time = time.time()
    time_since_activity = current_time - st.session_state.last_activity
    
    if time_since_activity > SESSION_TIMEOUT_SECONDS:
        # Session timed out
        st.session_state.authenticated = False
        st.session_state.user_id = None
        st.session_state.user_name = None
        logger.info(f"Session timed out for user after {time_since_activity:.1f} seconds")
        return False
    
    return True

def update_last_activity() -> None:
    """Update the last activity timestamp."""
    st.session_state.last_activity = time.time()

def display_top_navigation() -> None:
    """Display the top navigation bar with user info and settings."""
    # Custom CSS for top navigation
    st.markdown("""
        <style>
        .top-nav {
            background-color: #f0f2f6;
            padding: 0.5rem 1rem;
            border-bottom: 1px solid #ddd;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }
        .user-info {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        .welcome-text {
            font-weight: 500;
            color: #333;
        }
        .timeout-indicator {
            font-size: 0.8rem;
            color: #666;
            background-color: #e8f4fd;
            padding: 0.2rem 0.6rem;
            border-radius: 12px;
            border: 1px solid #bee5eb;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Calculate remaining session time
    time_since_activity = time.time() - st.session_state.last_activity
    remaining_time = max(0, SESSION_TIMEOUT_SECONDS - time_since_activity)
    
    col1, col2, col3 = st.columns([10, 2, 1])
    
    with col1:
        st.markdown(f"""
            <div class="welcome-text">
                {st.session_state.user_name}
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if remaining_time > 0:
            mins, secs = divmod(int(remaining_time), 60)
            st.markdown(f"""
                <div class="timeout-indicator">
                    Session: {mins:02d}:{secs:02d}
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
                <div class="timeout-indicator" style="background-color: #f8d7da; border-color: #f5c6cb; color: #721c24;">
                    ⚠️ Session expired
                </div>
            """, unsafe_allow_html=True)
    
    with col3:
        col_settings, col_logout = st.columns(2)
        
        with col_settings:
            if st.button("⚙️", help="Settings", key="settings_btn"):
                st.session_state.show_settings = not st.session_state.show_settings
                update_last_activity()
        
        with col_logout:
            if st.button("🚪", help="Logout", key="logout_btn"):
                st.session_state.authenticated = False
                st.session_state.user_id = None
                st.session_state.user_name = None
                st.session_state.show_settings = False
                logger.info(f"User {USER_ID} logged out")
                st.rerun()
    
    # Settings panel
    if st.session_state.show_settings:
        with st.expander("⚙️ Settings", expanded=True):
            st.markdown("### User Settings")
            st.write(f"**User ID:** {st.session_state.user_id}")
            st.write(f"**Name:** {st.session_state.user_name}")
            st.write(f"**Session Timeout:** {SESSION_TIMEOUT_SECONDS} seconds")
            
            st.markdown("### Session Information")
            login_time = datetime.fromtimestamp(st.session_state.last_activity - time_since_activity)
            st.write(f"**Login Time:** {login_time.strftime('%Y-%m-%d %H:%M:%S')}")
            st.write(f"**Last Activity:** {datetime.fromtimestamp(st.session_state.last_activity).strftime('%H:%M:%S')}")
            
            if st.button("🔄 Extend Session", help="Reset session timer"):
                update_last_activity()
                st.success("Session extended!")
                st.rerun()

def safe_import_modules() -> Dict[str, Any]:
    """
    Safely import required modules with error handling and fallback options.
    
    Returns:
        Dict containing successfully imported modules and error flags
    """
    modules = {
        'document_collections': None,
        'ui': None,
        'document_library': None,
        'errors': []
    }
    
    try:
        from document_collections import get_existing_collections
        modules['document_collections'] = get_existing_collections
        logger.info("Successfully imported document_collections module")
    except ImportError as e:
        error_msg = f"Failed to import document_collections: {str(e)}"
        modules['errors'].append(error_msg)
        logger.error(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error importing document_collections: {str(e)}"
        modules['errors'].append(error_msg)
        logger.error(error_msg)
    
    try:
        from ui import (
            page_manage_document_library,
            page_upload_file,
            page_companies,
            page_query_documents,
            page_portfolio
        )
        modules['ui'] = {
            'page_manage_document_library': page_manage_document_library,
            'page_upload_file': page_upload_file,
            'page_companies': page_companies,
            'page_query_documents': page_query_documents,
            'page_portfolio': page_portfolio
        }
        logger.info("Successfully imported ui module")
    except ImportError as e:
        error_msg = f"Failed to import ui module: {str(e)}"
        modules['errors'].append(error_msg)
        logger.error(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error importing ui module: {str(e)}"
        modules['errors'].append(error_msg)
        logger.error(error_msg)
    
    try:
        from document_library import get_document_library_index
        modules['document_library'] = get_document_library_index
        logger.info("Successfully imported document_library module")
    except ImportError as e:
        error_msg = f"Failed to import document_library: {str(e)}"
        modules['errors'].append(error_msg)
        logger.error(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error importing document_library: {str(e)}"
        modules['errors'].append(error_msg)
        logger.error(error_msg)
    
    return modules

def initialize_session_state() -> None:
    """
    Initialize and validate Streamlit session state with error recovery.
    """
    try:
        # Initialize authentication first
        initialize_auth_session_state()
        
        # Initialize page tracking with validation
        if 'current_page' not in st.session_state:
            st.session_state.current_page = DEFAULT_PAGE
            logger.info(f"Initialized session state with default page: {DEFAULT_PAGE}")
        
        # Validate current page exists in available pages
        if st.session_state.current_page not in PAGES:
            logger.warning(f"Invalid page '{st.session_state.current_page}' found, resetting to default")
            st.session_state.current_page = DEFAULT_PAGE
        
        # Initialize error tracking
        if 'app_errors' not in st.session_state:
            st.session_state.app_errors = []
        
        # Initialize module status
        if 'modules_loaded' not in st.session_state:
            st.session_state.modules_loaded = False
            
    except Exception as e:
        logger.error(f"Error initializing session state: {str(e)}")
        # Force reset session state on critical error
        st.session_state.current_page = DEFAULT_PAGE
        st.session_state.app_errors = [f"Session state initialization error: {str(e)}"]

def display_page_content(page: str, modules: Dict[str, Any]) -> None:
    """
    Display the content for the selected page with comprehensive error handling.
    
    Args:
        page: The current page to display
        modules: Dictionary containing imported modules
    """
    placeholder = st.empty()
    
    try:
        with placeholder.container():
            if page == "Manage Collections":
                if modules['ui'] and modules['ui'].get('page_manage_collections'):
                    modules['ui']['page_manage_collections']()
                else:
                    display_module_unavailable_message("Collections Management")
                    
            elif page == "Manage Documents":
                if modules['ui'] and modules['ui'].get('page_manage_document_library'):
                    modules['ui']['page_manage_document_library']()
                else:
                    display_module_unavailable_message("Document Library Management")
                    
            elif page == "Upload File":
                if modules['ui'] and modules['ui'].get('page_upload_file'):
                    modules['ui']['page_upload_file']()
                else:
                    display_module_unavailable_message("File Upload")
                    
            elif page == "Query Documents":
                if modules['ui'] and modules['ui'].get('page_query_documents'):
                    modules['ui']['page_query_documents']()
                else:
                    display_module_unavailable_message("Document Query")
                    
            elif page == "Portfolio":
                if modules['ui'] and modules['ui'].get('page_portfolio'):
                    modules['ui']['page_portfolio']()
                else:
                    display_module_unavailable_message("Portfolio")

            elif page == "About":
                display_about_page()
                
            else:
                st.error(f"Unknown page: {page}")
                logger.error(f"Attempted to display unknown page: {page}")
                
        # Update activity after successful page render
        update_last_activity()
                
    except Exception as e:
        logger.error(f"Error displaying page '{page}': {str(e)}")
        logger.error(f"Full traceback: {traceback.format_exc()}")
        
        st.error("An error occurred while loading this page.")
        st.error(f"Error details: {str(e)}")
        
        # Provide recovery options
        st.warning("Try the following:")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Refresh Page", key="refresh_page"):
                update_last_activity()
                st.rerun()
                
        with col2:
            if st.button("🏠 Go to Home", key="go_home"):
                st.session_state.current_page = DEFAULT_PAGE
                update_last_activity()
                st.rerun()
                
        with col3:
            if st.button("📋 Copy Error", key="copy_error"):
                st.write("Copy this error information:")
                st.code(f"Page: {page}\nError: {str(e)}\n{traceback.format_exc()}")

def display_module_unavailable_message(feature_name: str) -> None:
    """
    Display a user-friendly message when a module/feature is unavailable.
    
    Args:
        feature_name: Name of the unavailable feature
    """
    st.warning(f"🚧 {feature_name} Unavailable")
    st.info("""
    This feature is currently unavailable due to missing dependencies.
    
    **Possible solutions:**
    1. Check that all required modules are installed
    2. Verify the module files are in the correct location
    3. Check the application logs for detailed error information
    4. Contact your system administrator
    """)
    
    if st.button("🔄 Retry Loading Modules"):
        # Clear cached modules and retry
        if 'modules_loaded' in st.session_state:
            del st.session_state.modules_loaded
        update_last_activity()
        st.rerun()

def display_about_page() -> None:
    """Display the About page with comprehensive application information."""
    st.header("ℹ️ About")
    
    st.markdown("""
    ## Collective Bargaining Agreements Management System
    
    This application provides a comprehensive platform for managing collective bargaining agreement documents.
    
    ### Features:
    - **📚 Collections Management**: Organize documents into logical collections
    - **📄 Document Library**: Browse and manage your document repository
    - **📤 File Upload**: Add new documents to your collections
    - **🔍 Query System**: Advanced search and retrieval capabilities
    - **🔐 Authentication**: Session-based login with timeout protection
    
    ### Technical Information:
    - Built with Streamlit
    - Modular architecture for maintainability
    - Comprehensive error handling and recovery
    - Session timeout protection
    - Logging for debugging and monitoring
    
    ### Support:
    If you encounter issues, check the navigation sidebar for error information
    or contact your system administrator.
    """)
    
    # Display system status
    with st.expander("🔧 System Status"):
        st.write("**Python Version:**", sys.version)
        st.write("**Streamlit Version:**", st.__version__)
        st.write("**Session Timeout:**", f"{SESSION_TIMEOUT_SECONDS} seconds")
        
        # Display module status if available
        if 'app_errors' in st.session_state and st.session_state.app_errors:
            st.error("**Application Errors:**")
            for error in st.session_state.app_errors:
                st.write(f"• {error}")
        else:
            st.success("No critical errors detected")

def main(logging_implemented=False) -> None:
    """
    Main application entry point with comprehensive error handling and authentication.
    """
    try:
        # Configure Streamlit page
        st.set_page_config(
            page_title=APP_TITLE,
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Initialize session state
        initialize_session_state()
        
        # Check authentication and session timeout
        if not check_session_timeout() and logging_implemented:
            login_screen(
                logger=logger,
                USER_ID=USER_ID,
                USER_NAME=USER_NAME,
                USER_PASSWORD=USER_PASSWORD,
                time=time
            )
            return
        
        display_top_navigation()
        modules = safe_import_modules()
        if modules['errors']:
            st.session_state.app_errors = modules['errors']
        navigation_sidebar(
            modules=modules,
            PAGES=PAGES,
            update_last_activity=update_last_activity,
            logger=logger
        )
        current_page = st.session_state.current_page
        display_page_content(current_page, modules)
        
        logger.info(f"Successfully rendered page: {current_page}")
        
    except Exception as e:
        logger.critical(f"Critical error in main application: {str(e)}")
        logger.critical(f"Full traceback: {traceback.format_exc()}")
        
        # Display critical error to user
        st.error("🚨 Critical Application Error")
        st.error("The application encountered a critical error and cannot continue.")
        
        st.code(f"Error: {str(e)}")
        
        if st.button("🔄 Restart Application"):
            # Clear all session state and restart
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

if __name__ == "__main__":
    main()