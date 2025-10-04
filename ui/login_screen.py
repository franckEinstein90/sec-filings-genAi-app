import streamlit as st

def login_screen(
        logger, 
        USER_ID, USER_NAME, USER_PASSWORD, time) -> None:
    """Display the login screen."""
    st.markdown("""
        <div style="display: flex; justify-content: center; align-items: center; height: 20vh;">
            <div style="text-align: center; padding: 2rem; border: 1px solid #ddd; border-radius: 10px; background-color: #f9f9f9;background-color:blue;">
    """, unsafe_allow_html=True)
    
    
    # Check if this is a timeout scenario
    if 'authenticated' in st.session_state and not st.session_state.authenticated:
        if st.session_state.get('user_id') == USER_ID:
            st.warning("⏰ Your session has timed out due to inactivity. Please log in again.")
    
        
    col1, col2, col3 = st.columns([2, 1, 2])
    
    with col2:
        st.markdown(f"**User ID:** {USER_ID}")
        # Password input
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("🚪 Login", use_container_width=True):
            if password == USER_PASSWORD:
                st.session_state.authenticated = True
                st.session_state.user_id = USER_ID
                st.session_state.user_name = USER_NAME
                st.session_state.last_activity = time.time()
                logger.info(f"Successful login for user: {USER_ID}")
                st.rerun()
            else:
                st.error("❌ Invalid password")
                logger.warning(f"Failed login attempt for user: {USER_ID}")
    
    st.markdown("</div></div>", unsafe_allow_html=True)
