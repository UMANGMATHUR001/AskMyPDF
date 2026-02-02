
import streamlit as st
import hashlib
import uuid
from database import create_user


def init_auth():
    """Initialize authentication system"""
    if 'authenticated' not in st.session_state:
        st.session_state['authenticated'] = False
    if 'user_id' not in st.session_state:
        st.session_state['user_id'] = None


def check_authentication():
    """Check if user is authenticated or show guest login"""
    if st.session_state.get('authenticated', False):
        return True

    # Show guest login UI
    st.title("🔐 Login Required")
    st.write("Continue as guest to use the app.")

    if st.button("🚀 Continue as Guest"):
        return authenticate_user()

    return False


def authenticate_user():
    """Create temporary guest user"""
    if 'temp_user_id' not in st.session_state:
        st.session_state['temp_user_id'] = (
            f"user_{hashlib.md5(str(uuid.uuid4()).encode()).hexdigest()[:8]}"
        )

    user_id = st.session_state['temp_user_id']

    try:
        create_user(user_id)
        st.session_state['authenticated'] = True
        st.session_state['user_id'] = user_id
        return True

    except Exception as e:
        st.error(f"Authentication failed: {str(e)}")
        return False


def logout_user():
    """Log out the current user"""
    st.session_state['authenticated'] = False
    st.session_state['user_id'] = None

    keys_to_remove = [
        'current_doc_id', 'current_doc_content', 'current_summary',
        'qa_history', 'viewing_doc', 'temp_user_id'
    ]

    for key in keys_to_remove:
        if key in st.session_state:
            del st.session_state[key]


def get_current_user():
    if st.session_state.get('authenticated', False):
        return st.session_state.get('user_id')
    return None
