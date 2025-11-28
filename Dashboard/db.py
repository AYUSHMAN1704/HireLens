import mysql.connector
import pandas as pd
from mysql.connector import Error
import os

def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        port=3307,          # <— important
        user="admin",
        password="app_pass",
        database="jobs_db"
    )


def upload_csv_to_mysql(csv_path="Job_opportunities.csv"):
    """
    Upload CSV data to MySQL database
    """
    try:
        # Handle relative paths - get absolute path
        if not os.path.isabs(csv_path):
            # Get the directory where db.py is located
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # Go up one level to project root
            project_root = os.path.dirname(current_dir)
            csv_path = os.path.join(project_root, os.path.basename(csv_path))
        
        # Check if file exists
        if not os.path.exists(csv_path):
            return False, f"CSV file not found at: {csv_path}"
        
        # Read CSV file
        df = pd.read_csv(csv_path)
        
        # Convert date format from DD/MM/YYYY to YYYY-MM-DD
        df['Date Posted'] = pd.to_datetime(df['Date Posted'], format='%d/%m/%Y').dt.strftime('%Y-%m-%d')
        
        # Connect to database
        conn = get_connection()
        cursor = conn.cursor()
        
        # Insert data row by row
        insert_query = """
        INSERT INTO job_opportunities 
        (job_title, job_description, required_skills, salary_range, location, 
         company, experience_level, industry, job_type, date_posted)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        # Clear existing data (optional - remove if you want to keep old data)
        cursor.execute("TRUNCATE TABLE job_opportunities")
        
        # Insert each row
        for _, row in df.iterrows():
            cursor.execute(insert_query, (
                row['Job Title'],
                row['Job Description'],
                row['Required Skills'],
                row['Salary Range'],
                row['Location'],
                row['Company'],
                row['Experience Level'],
                row['Industry'],
                row['Job Type'],
                row['Date Posted']
            ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return True, f"Successfully uploaded {len(df)} records to MySQL!"
    
    except Error as e:
        return False, f"MySQL Error: {str(e)}"
    except Exception as e:
        return False, f"Error: {str(e)}"

def fetch_data():
    """
    Fetch all job data from MySQL
    """
    conn = get_connection()
    query = "SELECT * FROM job_opportunities"
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query)
    data = cursor.fetchall()
    df = pd.DataFrame(data)
    cursor.close()
    conn.close()
    return df