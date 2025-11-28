import streamlit as st
import pandas as pd
import plotly.express as px
import re
from datetime import datetime
from db import fetch_data

# Constants
COLOR_THEME = ["#1ABC9C", "#3498DB", "#9B59B6", "#E74C3C", "#F1C40F", "#2ECC71"]
CSS_STYLES = """
<style>
    /* Main container */
    .main {
        bacfkground-color: #F8F9FA;
    }
    
    /* Titles */
    h1, h2, h3, h4, h5, h6 {
        color: #2C3E50;
        font-family: 'Segoe UI', sans-serif;
    }
    
    /* Sidebar */
    .sidebar .sidebar-content {
        background: linear-gradient(195deg, #2C3E50 0%, #3498DB 100%);
        color: white;
    }
    
    /* Cards */
    .card {
        background: white;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
"""

@st.cache_data(ttl=3600)
def load_data():
    """Load and cache data with error handling"""
    try:
        df = fetch_data()
        if df is None or df.empty:
            return pd.DataFrame()
        
        # Convert date_posted to datetime
        df['date_posted'] = pd.to_datetime(df['date_posted'], errors='coerce')
        
        # Parse salary immediately after loading
        df[['salary_min', 'salary_max']] = df['salary_range'].apply(parse_salary).apply(pd.Series)
        
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()

def parse_salary(range_str):
    """Parse salary range into min and max values"""
    try:
        numbers = re.findall(r'£([\d,]+)', str(range_str))
        numbers = [float(num.replace(',', '')) for num in numbers]
        if len(numbers) == 2:
            return numbers[0], numbers[1]
        elif len(numbers) == 1:
            return numbers[0], numbers[0]
        return None, None
    except:
        return None, None

def apply_filters(df, locations, industries, experience, salary_range, date_range, search_query):
    """Apply all filters to the dataframe"""
    filtered_df = df.copy()
    
    if search_query:
        filtered_df = filtered_df[filtered_df['job_title'].str.contains(search_query, case=False, na=False)]
    
    if locations:
        filtered_df = filtered_df[filtered_df['location'].isin(locations)]
    
    if industries:
        filtered_df = filtered_df[filtered_df['industry'].isin(industries)]
    
    if experience:
        filtered_df = filtered_df[filtered_df['experience_level'].isin(experience)]
    
    # Only apply salary filter if salary data exists
    if salary_range and 'salary_min' in filtered_df.columns:
        filtered_df = filtered_df[
            (filtered_df['salary_min'] >= salary_range[0]) & 
            (filtered_df['salary_max'] <= salary_range[1])
        ]
    
    # Only apply date filter if dates are provided
    if date_range and len(date_range) == 2:
        start_date, end_date = date_range
        filtered_df = filtered_df[
            (filtered_df['date_posted'] >= pd.Timestamp(start_date)) & 
            (filtered_df['date_posted'] <= pd.Timestamp(end_date))
        ]
    
    return filtered_df

def display_metrics(df):
    """Display key metrics in columns"""
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Jobs", len(df))
    with col2:
        avg_salary = df['salary_max'].mean()
        st.metric("Avg Salary", f"₹{avg_salary:,.0f}" if not pd.isna(avg_salary) else "N/A")
    with col3:
        top_industry = df['industry'].value_counts().idxmax() if not df.empty else "N/A"
        st.metric("Top Industry", top_industry)
    with col4:
        if not df.empty and pd.notna(df['date_posted'].max()):
            recent_post = df['date_posted'].max().strftime("%Y-%m-%d")
        else:
            recent_post = "N/A"
        st.metric("Latest Post", recent_post)

def create_skills_chart(df, top_n):
    """Create interactive skills chart"""
    skills = df['required_skills'].str.split(', ').explode().value_counts().head(top_n)
    fig = px.bar(skills, orientation='h', title=f"Top {top_n} In-Demand Skills", 
                 labels={'value': 'Job Count', 'index': 'Skill'}, 
                 color_discrete_sequence=[COLOR_THEME[0]])
    fig.update_layout(showlegend=False)
    return fig

def create_salary_distribution(df):
    """Create interactive salary distribution chart"""
    fig = px.violin(df, y='salary_max', box=True, title="Salary Distribution", 
                    labels={'salary_max': 'Annual Salary (£)'}, color_discrete_sequence=[COLOR_THEME[1]])
    fig.update_layout(yaxis_tickprefix='£', yaxis_tickformat=',.0f')
    return fig

def eda_page():
    # Apply custom styles
    st.markdown(CSS_STYLES, unsafe_allow_html=True)
    st.title("📊 Job Market Analysis Dashboard")
    
    # Load data with progress
    with st.spinner("Loading data..."):
        df = load_data()
    
    if df.empty:
        st.warning("No data available. Please upload CSV to MySQL first using the sidebar button.")
        return
    
    # Debug: Show data info
    st.sidebar.markdown(f"**Data loaded:** {len(df)} records")
    
    # Sidebar Filters - Only show if data exists
    with st.sidebar:
        st.title("🔍 Filters")
        
        # Date Range Filter - with safety check
        if 'date_posted' in df.columns and df['date_posted'].notna().any():
            min_date = df['date_posted'].min()
            max_date = df['date_posted'].max()
            
            # Check if dates are valid
            if pd.notna(min_date) and pd.notna(max_date):
                date_range = st.date_input(
                    "Select Date Range", 
                    (min_date.date(), max_date.date()),
                    min_value=min_date.date(),
                    max_value=max_date.date()
                )
            else:
                date_range = None
                st.warning("Date data not available")
        else:
            date_range = None
        
        # Salary Filter - with safety check
        if 'salary_min' in df.columns and 'salary_max' in df.columns:
            salary_min = df['salary_min'].min()
            salary_max = df['salary_max'].max()
            
            if pd.notna(salary_min) and pd.notna(salary_max):
                salary_range = st.slider(
                    "Annual Salary (£)", 
                    int(salary_min), 
                    int(salary_max), 
                    (int(salary_min), int(salary_max))
                )
            else:
                salary_range = None
                st.warning("Salary data not available")
        else:
            salary_range = None
        
        # Text Search
        search_query = st.text_input("Search Job Titles")
        
        # Other Filters
        locations = st.multiselect("Locations", sorted(df['location'].unique())) if 'location' in df.columns else []
        industries = st.multiselect("Industries", sorted(df['industry'].unique())) if 'industry' in df.columns else []
        experience = st.multiselect("Experience Levels", sorted(df['experience_level'].unique())) if 'experience_level' in df.columns else []
    
    # Apply filters
    filtered_df = apply_filters(df, locations, industries, experience, salary_range, date_range, search_query)
    
    if filtered_df.empty:
        st.warning("No jobs match the selected filters. Try adjusting your filter criteria.")
        st.info(f"Total jobs in database: {len(df)}")
        return
    
    # Display metrics
    display_metrics(filtered_df)
    
    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["📈 Market Overview", "💼 Job Details", "📥 Data Export"])
    
    with tab1:
        st.header("Market Trends")
        col1, col2 = st.columns(2)
        
        with col1:
            top_n_skills = st.slider("Select number of skills", 3, 20, 10)
            st.plotly_chart(create_skills_chart(filtered_df, top_n_skills), use_container_width=True)
        
        with col2:
            st.plotly_chart(create_salary_distribution(filtered_df), use_container_width=True)
    
    with tab2:
        st.header("Job Analysis")
        top_jobs = filtered_df.nlargest(10, 'salary_max')
        st.dataframe(top_jobs, use_container_width=True)
    
    with tab3:
        st.header("Export Data")
        csv = filtered_df.to_csv(index=False)
        st.download_button("Download CSV", csv, "jobs_data.csv", "text/csv")

if __name__ == "__main__":
    eda_page()