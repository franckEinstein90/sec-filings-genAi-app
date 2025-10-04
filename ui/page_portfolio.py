from streamlit import session_state as ss
import requests
import streamlit as st
import os

def display_portfolio_page():
    st.title("Portfolio")
    st.write("Welcome to the Portfolio page!")
    #make a request get call to the backend to get the portfolio data
    portfolio_list_request = {
        "user_id": ss.user_id
    }
    library_endpoint = os.getenv("DOCUMENT_LIBRARY_API_ENDPOINT", None)
    get_response = requests.get(
        f"{library_endpoint}/api/v1/portfolio",
        params=portfolio_list_request,
        timeout=10
    )
    if get_response.status_code == 200:
        portfolio_data = get_response.json() 
        st.write("Portfolio Data:")
        st.json(portfolio_data)
    else:
        st.error(f"Failed to fetch portfolio data. Status code: {get_response.status_code}")

    # Add more content and functionality as needed