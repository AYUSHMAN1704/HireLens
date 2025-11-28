# import streamlit as st

# st.set_page_config(page_title="Job Market Analysis", layout="wide")

# # Add logo at the top of the sidebar using a relative path (ideal for GitHub sharing)
# st.sidebar.image("logo.jpg", width=150)
# st.sidebar.title("Navigation")

# from eda import eda_page
# from recommendation import recommendation_page

# page = st.sidebar.radio("Go to", ["📊 Job Market Analysis", "🔍 Job Recommendations"])

# if page == "📊 Job Market Analysis":
#     eda_page()
# elif page == "🔍 Job Recommendations":
#     recommendation_page()


import streamlit as st
st.set_page_config(page_title="Job Market Analysis", layout="wide")

# Add logo at the top of the sidebar
st.sidebar.image("logo.jpg", width=150)
st.sidebar.title("Navigation")

from eda import eda_page
from recommendation import recommendation_page
from db import upload_csv_to_mysql

# Add upload button in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("📤 Database Management")

if st.sidebar.button("Upload CSV to MySQL", use_container_width=True):
    with st.sidebar:
        with st.spinner("Uploading data..."):
            # db.py will automatically find it in project root
            success, message = upload_csv_to_mysql("Job_opportunities.csv")
            if success:
                st.success(message)
            else:
                st.error(message)

st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio("Go to", ["📊 Job Market Analysis", "🔍 Job Recommendations"])

if page == "📊 Job Market Analysis":
    eda_page()
elif page == "🔍 Job Recommendations":
    recommendation_page()