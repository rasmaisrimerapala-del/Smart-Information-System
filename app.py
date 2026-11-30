
import streamlit as st
import pandas as pd
import subprocess
import json
from pathlib import Path

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Student Information System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT = Path(__file__).resolve().parent
JAVA_PATH = PROJECT / "backend" / "out"

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
    .stApp {
        background-color: #f4f7fb;
    }

    [data-testid="stSidebar"] {
        background-color: #14243a;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    .welcome {
        background: linear-gradient(120deg, #14243a, #245b87);
        padding: 30px;
        border-radius: 16px;
        color: white;
        margin-bottom: 25px;
    }

    .welcome h1 {
        color: white;
        margin-bottom: 8px;
    }

    .welcome p {
        color: #e4edf7;
        font-size: 16px;
    }

    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #e3eaf2;
        box-shadow: 0 3px 12px rgba(20, 36, 58, 0.05);
    }

    .metric-label {
        color: #63758a;
        font-size: 14px;
    }

    .metric-value {
        color: #14243a;
        font-size: 29px;
        font-weight: 700;
        margin-top: 7px;
    }

    .section-heading {
        color: #14243a;
        font-size: 22px;
        font-weight: 700;
        margin-top: 15px;
        margin-bottom: 12px;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    [data-testid="stDataFrame"] {
        background: white;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- JAVA BACKEND CONNECTION ----------------

def run_java(*args):
    try:
        result = subprocess.run(
            [
                "java",
                "-cp",
                str(JAVA_PATH),
                "StudentSystem",
                *[str(arg) for arg in args]
            ],
            cwd=PROJECT,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return result.stderr.strip() or result.stdout.strip()

        return result.stdout.strip()

    except FileNotFoundError:
        return "Java was not found. Please check your Java installation."

    except Exception as e:
        return f"Error: {e}"

def get_students():
    output = run_java("list")

    try:
        data = json.loads(output)

        if isinstance(data, list):
            return data

        return []

    except (json.JSONDecodeError, TypeError):
        return []

# ---------------- COMMON DATA ----------------

students = get_students()

if students:
    df = pd.DataFrame(students)
else:
    df = pd.DataFrame(
        columns=["id", "name", "department", "gpa", "email"]
    )

if not df.empty:
    df["gpa"] = pd.to_numeric(df["gpa"], errors="coerce")

# ---------------- SIDEBAR ----------------


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("# 🎓 SIS")
    st.caption("STUDENT INFORMATION SYSTEM")
    st.divider()

    page = st.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Add Student",
        "Student Records",
        "Update Student",
        "Marks and Performance",
        "Student Profile",
        "Analytics",
        "Delete Student"
    ]
)

    st.divider()
    st.caption("Academic Management System")
    st.caption("Version 2.0")

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown("""
    <div class="welcome">
        <h1>Welcome to Student Information System 👋</h1>
        <p>Manage student information, academic records and performance
        from one simple dashboard.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Dashboard Overview")

    total_students = len(df)

    if total_students > 0:
        departments_count = df["department"].nunique()
        average_gpa = df["gpa"].mean()
        high_performers = (df["gpa"] >= 8.5).sum()
    else:
        departments_count = 0
        average_gpa = 0
        high_performers = 0

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        (c1, "Total Students", total_students, "👨‍🎓"),
        (c2, "Departments", departments_count, "🏢"),
        (c3, "Average GPA", f"{average_gpa:.2f}", "📊"),
        (c4, "GPA 8.5 and Above", high_performers, "🏆")
    ]

    for column, label, value, emoji in metrics:
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{emoji} {label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("")
    st.markdown('<div class="section-heading">Student Directory Preview</div>',
                unsafe_allow_html=True)

    if not df.empty:
        preview = df.tail(5).iloc[::-1]
        st.caption("Showing the five latest entries in the student data file.")

        st.dataframe(
            preview,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No student records available yet. Add your first student.")

    st.markdown("")
    st.markdown("### Quick Actions")

    q1, q2, q3 = st.columns(3)

    with q1:
        if st.button("➕ Add New Student", use_container_width=True):
            st.session_state["selected_page"] = "Add Student"
            st.rerun()

    with q2:
        if st.button("📋 View Student Records", use_container_width=True):
            st.session_state["selected_page"] = "Student Records"
            st.rerun()

    with q3:
        if st.button("📈 View Analytics", use_container_width=True):
            st.session_state["selected_page"] = "Analytics"
            st.rerun()
# ---------------- STUDENT PROFILE ----------------

elif page == "Student Profile":

    st.title("👤 Student Profile")
    st.write("View individual student information.")

    if not df.empty:

        student_ids = df["id"].astype(str).tolist()

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        student = df[
            df["id"].astype(str) == selected_id
        ].iloc[0]

        st.divider()

        st.subheader(str(student["name"]))

        st.info("Student Academic Information")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Personal Details")
            st.write("**Student ID:**", student["id"])
            st.write("**Full Name:**", student["name"])
            st.write("**Email:**", student["email"])

        with col2:
            st.markdown("### Academic Details")
            st.write("**Department:**", student["department"])
            st.metric("Current GPA", f"{student['gpa']:.2f} / 10")

        st.divider()

        st.success("Student profile loaded successfully.")

    else:
        st.info("No student records available. Add a student first.")

# ---------------- MARKS AND PERFORMANCE ----------------

elif page == "Marks and Performance":

    st.title("📊 Marks and Performance")
    st.write("Manage student subject marks and academic results.")

    marks_file = PROJECT / "backend" / "data" / "marks.csv"

    # Create data folder if it does not exist
    marks_file.parent.mkdir(parents=True, exist_ok=True)

    if not df.empty:

        student_ids = df["id"].astype(str).tolist()

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        student = df[
            df["id"].astype(str) == selected_id
        ].iloc[0]

        st.subheader(str(student["name"]))
        st.write("Department:", student["department"])

        st.divider()

        st.subheader("Add Subject Marks")

        # Add Subject Marks Form
        with st.form("marks_form"):

            subject = st.text_input(
                "Enter Subject",
                placeholder="Enter any subject name..."
            )

            marks = st.number_input(
                "Marks Obtained",
                min_value=0,
                max_value=100,
                value=75,
                step=1
            )

            total_marks = 100

            submitted = st.form_submit_button("Save Marks")

            if submitted:

                if not subject.strip():

                    st.warning("Please enter a subject name.")

                else:

                    subject = subject.strip()

                    # Read existing marks
                    if marks_file.exists() and marks_file.stat().st_size > 0:

                        marks_data = pd.read_csv(
                            marks_file,
                            dtype={"student_id": str}
                        )

                    else:

                        marks_data = pd.DataFrame(
                            columns=[
                                "student_id",
                                "student_name",
                                "subject",
                                "marks",
                                "total_marks"
                            ]
                        )

                    # Check whether subject already exists
                    existing = (
                        (marks_data["student_id"] == selected_id)
                        &
                        (marks_data["subject"].str.strip().str.lower() == subject.lower())
                    )

                    new_record = {
                        "student_id": selected_id,
                        "student_name": student["name"],
                        "subject": subject,
                        "marks": marks,
                        "total_marks": total_marks
                    }

                    if existing.any():

                        marks_data.loc[existing, [
                            "student_name",
                            "subject",
                            "marks",
                            "total_marks"
                        ]] = [
                            student["name"],
                            subject,
                            marks,
                            total_marks
                        ]

                        message = "Subject marks updated successfully."

                    else:

                        marks_data = pd.concat(
                            [
                                marks_data,
                                pd.DataFrame([new_record])
                            ],
                            ignore_index=True
                        )

                        message = "Marks saved successfully."

                    # Save to CSV file
                    marks_data.to_csv(
                        marks_file,
                        index=False
                    )

                    st.success(message)
                    st.rerun()

        st.divider()

        # Academic Performance Report
        st.subheader("Academic Performance Report")

        if marks_file.exists() and marks_file.stat().st_size > 0:

            marks_data = pd.read_csv(
                marks_file,
                dtype={"student_id": str}
            )

            student_marks = marks_data[
                marks_data["student_id"] == selected_id
            ].copy()

            if not student_marks.empty:

                total_obtained = student_marks["marks"].sum()

                maximum_marks = student_marks["total_marks"].sum()

                percentage = (
                    total_obtained / maximum_marks * 100
                    if maximum_marks > 0 else 0
                )

                c1, c2, c3 = st.columns(3)

                c1.metric("Subjects", len(student_marks))

                c2.metric(
                    "Total Marks",
                    f"{total_obtained}/{maximum_marks}"
                )

                c3.metric(
                    "Percentage",
                    f"{percentage:.1f}%"
                )

                st.progress(float(percentage / 100))

                st.markdown("### Subject-wise Marks")

                st.dataframe(
                    student_marks,
                    use_container_width=True,
                    hide_index=True
                )

                st.bar_chart(
                    student_marks.set_index("subject")["marks"]
                )

                report = student_marks.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "⬇️ Download Performance Report",
                    data=report,
                    file_name=f"marks_{selected_id}.csv",
                    mime="text/csv"
                )

            else:

                st.info("No marks entered for this student yet.")

        else:

            st.info("Add subject marks to generate a performance report.")

    else:

        st.warning("Please add students before entering marks.")

# ---------------- ADD STUDENT ----------------

elif page == "Add Student":

    st.title("➕ Add New Student")
    st.write("Enter the student's details below.")

    with st.form("add_student_form"):

        student_id = st.text_input("Student ID")
        name = st.text_input("Full Name")


        department = st.text_input(
    "Department",
    placeholder="Enter your department"
)

        gpa = st.number_input(
            "GPA",
            min_value=0.0,
            max_value=10.0,
            value=8.0,
            step=0.1
        )

        email = st.text_input("Email Address")

        submitted = st.form_submit_button(
            "Add Student",
            use_container_width=True
        )

        if submitted:
            if not student_id or not name or not email:
                st.error("Please fill in all the fields.")

            elif "@" not in email or "." not in email:
                st.error("Please enter a valid email address.")

            elif not df.empty and student_id in df["id"].astype(str).values:
                st.error("This Student ID already exists.")

            else:
                output = run_java(
                    "add",
                    student_id,
                    name,
                    department,
                    gpa,
                    email
                )

                if "successfully" in output.lower():
                    st.success(output)
                    st.rerun()
                else:
                    st.error(output or "Unable to add student.")

# ---------------- STUDENT RECORDS ----------------

elif page == "Student Records":

    st.title("📋 Student Records")
    st.write("View and search all registered students.")

    if not df.empty:

        search = st.text_input(
            "🔍 Search by Student ID or Name",
            placeholder="Enter ID or student name"
        )

        departments = ["All"] + sorted(
            df["department"].dropna().astype(str).unique().tolist()
        )

        selected_department = st.selectbox(
            "Filter by Department",
            departments
        )

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["id"].astype(str).str.contains(
                    search, case=False, na=False
                )
                |
                filtered_df["name"].astype(str).str.contains(
                    search, case=False, na=False
                )
            ]

        if selected_department != "All":
            filtered_df = filtered_df[
                filtered_df["department"] == selected_department
            ]

        st.caption(f"Records found: {len(filtered_df)}")

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Student Records",
            data=csv_data,
            file_name="student_records.csv",
            mime="text/csv"
        )

    else:
        st.info("No student records found. Please add students first.")

# ---------------- UPDATE STUDENT ----------------

elif page == "Update Student":

    st.title("✏️ Update Student Details")

    if not df.empty:

        student_ids = df["id"].astype(str).tolist()

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        student = df[
            df["id"].astype(str) == selected_id
        ].iloc[0]

        with st.form("update_student_form"):

            new_name = st.text_input(
                "Full Name",
                value=str(student["name"])
            )

            departments = [
                "CSE", "Data Science", "ECE", "EEE",
                "Mechanical", "Civil", "Other"
            ]

            current_department = str(student["department"])

            if current_department not in departments:
                departments.append(current_department)

            new_department = st.selectbox(
                "Department",
                departments,
                index=departments.index(current_department)
            )

            new_gpa = st.number_input(
                "GPA",
                min_value=0.0,
                max_value=10.0,
                value=float(student["gpa"]),
                step=0.1
            )

            new_email = st.text_input(
                "Email Address",
                value=str(student["email"])
            )

            update_button = st.form_submit_button(
                "Save Changes",
                use_container_width=True
            )

            if update_button:

                if not new_name.strip() or not new_email.strip():
                    st.error("Name and email cannot be empty.")

                elif "@" not in new_email or "." not in new_email:
                    st.error("Please enter a valid email address.")

                else:
                    output = run_java(
                        "update",
                        selected_id,
                        new_name,
                        new_department,
                        new_gpa,
                        new_email
                    )

                    if "successfully" in output.lower():
                        st.success(output)
                        st.rerun()
                    else:
                        st.error(output or "Unable to update student.")

    else:
        st.info("No student records available to update.")

# ---------------- DELETE STUDENT ----------------

elif page == "Delete Student":

    st.title("🗑️ Delete Student")

    if not df.empty:

        student_ids = df["id"].astype(str).tolist()

        selected_id = st.selectbox(
            "Select Student ID to Delete",
            student_ids
        )

        student = df[
            df["id"].astype(str) == selected_id
        ].iloc[0]

        st.warning(
            f"You selected: {student['name']} "
            f"(ID: {selected_id})"
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this student record."
        )

        if st.button("Delete Student", use_container_width=True):

            if confirm:
                output = run_java("delete", selected_id)

                if "successfully" in output.lower():
                    st.success(output)
                    st.rerun()
                else:
                    st.error(output or "Unable to delete student.")

            else:
                st.error("Please confirm before deleting.")

    else:
        st.info("No student records available to delete.")
# ---------------- ANALYTICS ----------------

elif page == "Analytics":

    st.title("📈 Student Analytics")
    st.write("Understand student distribution and academic performance.")

    if not df.empty:

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Students by Department")

            department_counts = df["department"].value_counts()

            st.bar_chart(department_counts)

        with col2:
            st.subheader("GPA Distribution")

            gpa_data = df["gpa"].dropna()

            if not gpa_data.empty:

                gpa_counts = pd.cut(
                    gpa_data,
                    bins=[0, 2, 4, 6, 8, 10],
                    include_lowest=True
                ).value_counts().sort_index()

                gpa_counts.index = gpa_counts.index.astype(str)

                st.bar_chart(gpa_counts)

            else:
                st.info("No GPA data available.")

    else:
        st.info("No student records available for analytics.")
# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#718096; padding:10px;">
        Student Information System | Academic Management Dashboard
        <br>
        Developed using Java and Python Streamlit
    </div>
    """,
    unsafe_allow_html=True
)