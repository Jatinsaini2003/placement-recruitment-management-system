import streamlit as st
import mysql.connector
import pandas as pd
from dotenv import load_dotenv
import os
import plotly.express as px
import hashlib

# Password Hashing Function
def hash_password(password):

    return hashlib.sha256(password.encode()).hexdigest()

# Load environment variables
load_dotenv()

# MySQL Connection
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = connection.cursor()

# Streamlit Config
st.set_page_config(
    page_title="Placement Recruitment System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("🎓 Placement Recruitment Management System")

# Sidebar
st.sidebar.title("Navigation")

option = st.sidebar.selectbox(
    "Select Option",
    (
        "Home",
        "Students",
        "Companies",
        "Jobs",
        "Analytics",
        "Login",
        "Admin"
    )
)
st.sidebar.markdown("---")
st.sidebar.success("Placement Recruitment Portal")
st.sidebar.markdown("Built using MySQL + Python + Streamlit")
st.sidebar.markdown("---")

# Home Page
if option == "Home":

    st.header("🏠 Home Dashboard")

    st.write(
        "Welcome to the Placement Recruitment Management System"
    )

    col1, col2, col3 = st.columns(3)

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM companies")
    total_companies = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs")
    total_jobs = cursor.fetchone()[0]

    col1.metric("Students", total_students)
    col2.metric("Companies", total_companies)
    col3.metric("Jobs", total_jobs)

# Students Page
elif option == "Students":

    st.header("👨‍🎓 Students Section")

    # Registration Form
    st.subheader("➕ Register New Student")

    with st.form("student_form"):

        full_name = st.text_input("Full Name")

        email = st.text_input("Email")

        phone = st.text_input("Phone")

        branch = st.selectbox(
            "Branch",
            ["CSE", "IT", "ECE", "ME", "CE"]
        )

        cgpa = st.number_input(
            "CGPA",
            min_value=0.0,
            max_value=10.0,
            step=0.1
        )

        graduation_year = st.number_input(
            "Graduation Year",
            min_value=2024,
            max_value=2030,
            step=1
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        submit_button = st.form_submit_button("Register Student")

    # Insert Data
    if submit_button:

        query = """
        INSERT INTO students
        (full_name, email, phone, branch, cgpa, graduation_year, password_hash)

        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        hashed_password = hash_password(password)

        values = (
            full_name,
            email,
            phone,
            branch,
            cgpa,
            graduation_year,
            hashed_password
        )

        cursor.execute(query, values)

        connection.commit()

        st.success("✅ Student Registered Successfully!")

    # Display Students Data
    st.subheader("📋 Students Data")

    query = "SELECT * FROM students"

    df = pd.read_sql(query, connection)

    st.dataframe(df)

# Companies Page
elif option == "Companies":

    st.header("🏢 Companies Data")

    query = "SELECT * FROM companies"

    df = pd.read_sql(query, connection)

    st.dataframe(df)

# Analytics Page
elif option == "Analytics":

    st.header("📊 Analytics Dashboard")

    # =========================================
    # Branch-wise Student Count
    # =========================================

    st.subheader("🎓 Branch-wise Students")

    query = """
    SELECT
        branch,
        COUNT(*) AS total_students
    FROM students
    GROUP BY branch
    """

    df_branch = pd.read_sql(query, connection)

    fig_branch = px.bar(
        df_branch,
        x="branch",
        y="total_students",
        title="Branch-wise Student Count"
    )

    st.plotly_chart(fig_branch)

    # =========================================
    # Company-wise Applications
    # =========================================

    st.subheader("🏢 Company-wise Applications")

    query = """
    SELECT

        companies.company_name,

        COUNT(applications.application_id)
        AS total_applications

    FROM applications

    JOIN jobs
    ON applications.job_id = jobs.job_id

    JOIN companies
    ON jobs.company_id = companies.company_id

    GROUP BY companies.company_name
    """

    df_company = pd.read_sql(query, connection)

    fig_company = px.pie(
        df_company,
        names="company_name",
        values="total_applications",
        title="Applications Per Company"
    )

    st.plotly_chart(fig_company)

    # =========================================
    # Placement Statistics
    # =========================================

    st.subheader("📌 Placement Statistics")

    total_students_query = """
    SELECT COUNT(*) FROM students
    """

    cursor.execute(total_students_query)

    total_students = cursor.fetchone()[0]

    selected_students_query = """
    SELECT COUNT(*) FROM applications
    WHERE status = 'Selected'
    """

    cursor.execute(selected_students_query)

    selected_students = cursor.fetchone()[0]

    placement_percentage = (
        selected_students / total_students
    ) * 100

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Students",
        total_students
    )

    col2.metric(
        "Selected Students",
        selected_students
    )

    col3.metric(
        "Placement Percentage",
        f"{placement_percentage:.2f}%"
    )

    # =========================================
    # Student Applications Report
    # =========================================

    st.subheader("📋 Student Applications Report")

    query = """
    SELECT

        students.full_name,

        companies.company_name,

        jobs.job_role,

        applications.status

    FROM applications

    JOIN students
    ON applications.student_id = students.student_id

    JOIN jobs
    ON applications.job_id = jobs.job_id

    JOIN companies
    ON jobs.company_id = companies.company_id
    """

    df_report = pd.read_sql(query, connection)

    st.dataframe(df_report)

    # =========================================
    # Company-wise Selected Students
    # =========================================

    st.subheader("🏆 Company-wise Selected Students")

    query = """
    SELECT

        companies.company_name,

        COUNT(*) AS selected_students

    FROM applications

    JOIN jobs
    ON applications.job_id = jobs.job_id

    JOIN companies
    ON jobs.company_id = companies.company_id

    WHERE applications.status = 'Selected'

    GROUP BY companies.company_name
    """

    df_selected = pd.read_sql(query, connection)

    st.dataframe(df_selected)

    # =========================================
    # Branch-wise Placements
    # =========================================

    st.subheader("🎯 Branch-wise Placements")

    query = """
    SELECT

        students.branch,

        COUNT(*) AS placed_students

    FROM applications

    JOIN students
    ON applications.student_id = students.student_id

    WHERE applications.status = 'Selected'

    GROUP BY students.branch
    """

    df_branch_placement = pd.read_sql(query, connection)

    fig_branch_placement = px.bar(
        df_branch_placement,
        x="branch",
        y="placed_students",
        title="Branch-wise Placements"
    )

    st.plotly_chart(fig_branch_placement)

    # =========================================
    # Highest Package Company
    # =========================================

    st.subheader("💰 Highest Package Company")

    query = """
    SELECT
        company_name,
        package_lpa
    FROM companies
    ORDER BY package_lpa DESC
    LIMIT 1
    """

    df_highest = pd.read_sql(query, connection)

    st.dataframe(df_highest)
    
elif option == "Login":

    st.header("🔐 Student Login")

    email = st.text_input("Enter Email")

    password = st.text_input(
        "Enter Password",
        type="password"
    )

    login_button = st.button("Login")

    if login_button:

        hashed_password = hash_password(password)

        query = """
        SELECT * FROM students
        WHERE email = %s
        AND password_hash = %s
        """

        values = (
            email,
            hashed_password
        )

        cursor.execute(query, values)

        result = cursor.fetchone()

        if result:

            st.success("✅ Login Successful!")

            st.write(f"Welcome {result[1]}")

        else:

            st.error("❌ Invalid Email or Password")
            
elif option == "Jobs":

    st.header("💼 Available Jobs")

    # Show Jobs
    query = """
    SELECT
        jobs.job_id,
        companies.company_name,
        jobs.job_role,
        jobs.salary_package,
        jobs.min_cgpa,
        jobs.deadline

    FROM jobs

    JOIN companies
    ON jobs.company_id = companies.company_id
    """

    df = pd.read_sql(query, connection)

    st.dataframe(df)

    st.subheader("🚀 Apply For Job")

    # Student ID
    student_id = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1
    )

    # Job Selection
    job_id = st.number_input(
        "Enter Job ID",
        min_value=1,
        step=1
    )

    apply_button = st.button("Apply")

    if apply_button:

        try:

            cursor.callproc(
                'apply_for_job',
                [student_id, job_id]
            )

            connection.commit()

            st.success("✅ Applied Successfully!")

        except Exception as e:

            st.error(f"❌ {e}")
            
elif option == "Admin":

    st.header("🛠️ Admin Panel")

    # -----------------------------------
    # Admin Login
    # -----------------------------------

    st.subheader("🔐 Admin Login")

    admin_username = st.text_input(
        "Admin Username"
    )

    admin_password = st.text_input(
        "Admin Password",
        type="password"
    )

    admin_login_button = st.button(
        "Admin Login"
    )

    if admin_login_button:

        hashed_password = hash_password(
            admin_password
        )

        query = """
        SELECT * FROM admins
        WHERE username = %s
        AND password_hash = %s
        """

        values = (
            admin_username,
            hashed_password
        )

        cursor.execute(query, values)

        admin_result = cursor.fetchone()

        if admin_result:

            st.success("✅ Admin Login Successful!")

            # =====================================
            # Add Company Section
            # =====================================

            st.subheader("🏢 Add New Company")

            with st.form("company_form"):

                company_name = st.text_input(
                    "Company Name"
                )

                location = st.text_input(
                    "Location"
                )

                package_lpa = st.number_input(
                    "Package (LPA)",
                    min_value=1.0
                )

                eligibility_cgpa = st.number_input(
                    "Eligibility CGPA",
                    min_value=0.0,
                    max_value=10.0
                )

                add_company_button = st.form_submit_button(
                    "Add Company"
                )

            if add_company_button:

                query = """
                INSERT INTO companies
                (
                    company_name,
                    location,
                    package_lpa,
                    eligibility_cgpa
                )

                VALUES (%s, %s, %s, %s)
                """

                values = (
                    company_name,
                    location,
                    package_lpa,
                    eligibility_cgpa
                )

                cursor.execute(query, values)

                connection.commit()

                st.success("✅ Company Added Successfully!")

            # =====================================
            # Add Job Section
            # =====================================

            st.subheader("💼 Add New Job")

            with st.form("job_form"):

                company_id = st.number_input(
                    "Company ID",
                    min_value=1,
                    step=1
                )

                job_role = st.text_input(
                    "Job Role"
                )

                job_type = st.selectbox(
                    "Job Type",
                    ["Full-Time", "Internship"]
                )

                salary_package = st.number_input(
                    "Salary Package",
                    min_value=1.0
                )

                min_cgpa = st.number_input(
                    "Minimum CGPA",
                    min_value=0.0,
                    max_value=10.0
                )

                deadline = st.date_input(
                    "Application Deadline"
                )

                add_job_button = st.form_submit_button(
                    "Add Job"
                )

            if add_job_button:

                query = """
                INSERT INTO jobs
                (
                    company_id,
                    job_role,
                    job_type,
                    salary_package,
                    min_cgpa,
                    deadline
                )

                VALUES (%s, %s, %s, %s, %s, %s)
                """

                values = (
                    company_id,
                    job_role,
                    job_type,
                    salary_package,
                    min_cgpa,
                    deadline
                )

                cursor.execute(query, values)

                connection.commit()

                st.success("✅ Job Added Successfully!")

            # =====================================
            # View Applications
            # =====================================

            st.subheader("📋 Student Applications")

            query = """
            SELECT

                students.full_name,

                companies.company_name,

                jobs.job_role,

                applications.status

            FROM applications

            JOIN students
            ON applications.student_id = students.student_id

            JOIN jobs
            ON applications.job_id = jobs.job_id

            JOIN companies
            ON jobs.company_id = companies.company_id
            """

            df = pd.read_sql(query, connection)

            st.dataframe(df)

        else:

            st.error("❌ Invalid Admin Credentials")
            
st.markdown("---")
st.caption("Developed by Jatin Saini using MySQL, Python & Streamlit")