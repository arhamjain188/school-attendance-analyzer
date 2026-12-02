
import os
from datetime import date

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# ----------------------------------
# 1. PAGE SETTINGS AND FILES
# ----------------------------------

st.set_page_config(
    page_title="School Attendance Analyzer",
    page_icon="📊",
    layout="wide"
)

FOLDER = os.path.dirname(os.path.abspath(__file__))

ATTENDANCE_FILE = os.path.join(FOLDER, "attendance.csv")
STUDENTS_FILE = os.path.join(FOLDER, "students.csv")


# ----------------------------------
# 2. DELETE STUDENTS DATA
# ----------------------------------

def delete_student():
    global df, students

    name = input("Enter student name to delete: ")

    if name in students:
        confirm = input("Are you sure you want to delete " + name + "? (yes/no): ")

        if confirm.lower() == "yes":
            students.remove(name)

            df = df[df["Name"] != name]

            df.to_csv("attendance.csv", index=False)

            print("Student deleted successfully!")

        else:
            print("Deletion cancelled.")

    else:
        print("Student not found!")

# ----------------------------------
# 3. LOAD ATTENDANCE DATA
# ----------------------------------

def load_attendance():

    if os.path.exists(ATTENDANCE_FILE):

        try:
            df = pd.read_csv(ATTENDANCE_FILE)

        except pd.errors.EmptyDataError:
            df = pd.DataFrame(
                columns=["Date", "Name", "Status"]
            )

        required_columns = ["Date", "Name", "Status"]

        if not all(column in df.columns for column in required_columns):
            st.error(
                "Your attendance.csv has an unexpected format. "
                "Please check your backup or correct the column names."
            )
            st.stop()

    else:
        df = pd.DataFrame(
            columns=["Date", "Name", "Status"]
        )

    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    )

    df["Name"] = df["Name"].fillna("").astype(str).str.strip()

    df["Status"] = (
        df["Status"].fillna("").astype(str).str.strip().str.title()
    )

    df = df[
        (df["Name"] != "") &
        (df["Status"].isin(["Present", "Absent"])) &
        (df["Date"].notna())
    ]

    return df


# ----------------------------------
# 4. LOAD STUDENT LIST
# ----------------------------------

def load_students(df):

    if os.path.exists(STUDENTS_FILE):

        try:
            student_df = pd.read_csv(STUDENTS_FILE)

            if "Name" not in student_df.columns:
                st.error("students.csv must contain a Name column.")
                st.stop()

            students = (
                student_df["Name"]
                .dropna()
                .astype(str)
                .str.strip()
                .tolist()
            )

        except pd.errors.EmptyDataError:
            students = []

    else:
        students = []

    # Include names already present in attendance records
    old_names = df["Name"].unique().tolist()

    for name in old_names:
        if name not in students:
            students.append(name)

    students = sorted(set(students), key=str.lower)

    pd.DataFrame({"Name": students}).to_csv(
        STUDENTS_FILE, index=False
    )

    return students


df = load_attendance()
students = load_students(df)


# ----------------------------------
# 5. SAVE ATTENDANCE
# ----------------------------------

def save_attendance(data):

    data.to_csv(
        ATTENDANCE_FILE,
        index=False,
        date_format="%Y-%m-%d"
    )


# ----------------------------------
# 6. SIDEBAR NAVIGATION
# ----------------------------------

st.sidebar.title("🏫 Attendance System")

page = st.sidebar.radio(
    "Navigate",
    [
        "Dashboard",
        "Manage Students",
        "Mark Attendance",
        "Records & Search",
        "Defaulter List",
        "Monthly Analysis",
        "Analytics & Export"
    ]
)

st.sidebar.divider()
st.sidebar.write("School Attendance Analyzer")
st.sidebar.caption("Version 3.0")


# ----------------------------------
# 7. DASHBOARD
# ----------------------------------

if page == "Dashboard":

    st.title("📊 School Attendance Dashboard")

    total_students = len(students)
    total_days = df["Date"].nunique()

    if len(df) > 0:
        overall_attendance = (
            (df["Status"] == "Present").mean() * 100
        )
    else:
        overall_attendance = 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Attendance Days", total_days)
    col3.metric("Total Records", len(df))
    col4.metric(
        "Overall Attendance",
        f"{overall_attendance:.2f}%"
    )

    st.divider()

    st.subheader("Recent Attendance Records")

    if len(df) > 0:

        recent = df.sort_values(
            "Date", ascending=False
        ).head(10)

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No attendance records available yet.")

    st.subheader("Quick Information")

    st.write(f"Total students registered: **{total_students}**")
    st.write(f"Total attendance days recorded: **{total_days}**")


# ----------------------------------
# 8. MANAGE STUDENTS
# ----------------------------------

elif page == "Manage Students":

    st.title("👨‍🎓 Manage Students")

    st.subheader("Add a New Student")

    with st.form("add_student_form"):

        new_name = st.text_input("Enter Student Name")

        submitted = st.form_submit_button("Add Student")

        if submitted:

            new_name = new_name.strip()

            if new_name == "":
                st.warning("Please enter a student name.")

            elif any(
                name.lower() == new_name.lower()
                for name in students
            ):
                st.warning("This student already exists.")

            else:

                students.append(new_name)

                pd.DataFrame(
                    {"Name": sorted(students, key=str.lower)}
                ).to_csv(STUDENTS_FILE, index=False)

                st.success("Student added successfully!")
                st.rerun()

    st.divider()

    st.subheader("Registered Students")

    if students:
        student_table = pd.DataFrame(
            {"Student Name": students}
        )

        st.dataframe(
            student_table,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No students registered yet.")


# ----------------------------------
# 9. MARK ATTENDANCE
# ----------------------------------

elif page == "Mark Attendance":

    st.title("📝 Mark Daily Attendance")

    if len(students) == 0:

        st.warning("Please add students before marking attendance.")

    else:

        selected_date = st.date_input(
            "Select Attendance Date",
            value=date.today()
        )

        date_already_recorded = (
            df["Date"].dt.date == selected_date
        ).any()

        if date_already_recorded:

            st.warning(
                "Attendance has already been recorded for this date."
            )

        else:

            st.write("Select Present or Absent for each student.")

            with st.form("attendance_form"):

                attendance_status = {}

                for i, name in enumerate(students):

                    attendance_status[name] = st.selectbox(
                        name,
                        ["Present", "Absent"],
                        key=f"status_{i}"
                    )

                submitted = st.form_submit_button(
                    "Save Attendance"
                )

                if submitted:

                    new_records = []

                    for name, status in attendance_status.items():

                        new_records.append({
                            "Date": pd.Timestamp(selected_date),
                            "Name": name,
                            "Status": status
                        })

                    new_df = pd.DataFrame(new_records)

                    updated_df = pd.concat(
                        [df, new_df],
                        ignore_index=True
                    )

                    save_attendance(updated_df)

                    st.success("Attendance saved successfully!")
                    st.rerun()


# ----------------------------------
# 10. RECORDS AND SEARCH
# ----------------------------------

elif page == "Records & Search":

    st.title("🔍 Attendance Records & Search")

    search_name = st.text_input(
        "Search Student by Name"
    )

    if len(df) > 0:

        filtered_df = df.copy()

        if search_name.strip() != "":

            filtered_df = filtered_df[
                filtered_df["Name"].str.contains(
                    search_name,
                    case=False,
                    na=False
                )
            ]

        st.dataframe(
            filtered_df.sort_values(
                "Date", ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        st.write(f"Records found: **{len(filtered_df)}**")

    else:
        st.info("No attendance records available.")


# ----------------------------------
# 11. DEFAULTER LIST
# ----------------------------------

elif page == "Defaulter List":

    st.title("⚠️ Attendance Defaulter List")

    threshold = st.slider(
        "Minimum Required Attendance (%)",
        min_value=50,
        max_value=100,
        value=75
    )

    if len(df) > 0:

        report = df.groupby("Name").agg(
            Total_Days=("Status", "count"),
            Present_Days=(
                "Status",
                lambda x: (x == "Present").sum()
            )
        ).reset_index()

        report["Attendance_Percentage"] = (
            report["Present_Days"] /
            report["Total_Days"] * 100
        )

        defaulters = report[
            report["Attendance_Percentage"] < threshold
        ]

        st.write(
            f"Students below {threshold}% attendance:"
        )

        if len(defaulters) > 0:

            st.dataframe(
                defaulters.round(2),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.success("No attendance defaulters found!")

    else:
        st.info("Mark attendance first to generate this report.")


# ----------------------------------
# 12. MONTHLY ANALYSIS
# ----------------------------------

elif page == "Monthly Analysis":

    st.title("📅 Monthly Attendance Analysis")

    if len(df) > 0:

        df["Month"] = df["Date"].dt.strftime("%Y-%m")

        months = sorted(df["Month"].unique())

        selected_month = st.selectbox(
            "Select Month",
            months
        )

        monthly_df = df[
            df["Month"] == selected_month
        ]

        monthly_report = monthly_df.groupby("Name").agg(
            Total_Days=("Status", "count"),
            Present_Days=(
                "Status",
                lambda x: (x == "Present").sum()
            )
        ).reset_index()

        monthly_report["Attendance_Percentage"] = (
            monthly_report["Present_Days"] /
            monthly_report["Total_Days"] * 100
        )

        st.subheader(f"Report for {selected_month}")

        st.dataframe(
            monthly_report.round(2),
            use_container_width=True,
            hide_index=True
        )

        average = monthly_report[
            "Attendance_Percentage"
        ].mean()

        st.metric(
            "Monthly Average Attendance",
            f"{average:.2f}%"
        )

    else:
        st.info("No records available for monthly analysis.")


# ----------------------------------
# 13. ANALYTICS AND CHARTS
# ----------------------------------

elif page == "Analytics & Export":

    st.title("📈 Attendance Analytics")

    if len(df) > 0:

        report = df.groupby("Name").agg(
            Total_Days=("Status", "count"),
            Present_Days=(
                "Status",
                lambda x: (x == "Present").sum()
            )
        ).reset_index()

        report["Attendance_Percentage"] = (
            report["Present_Days"] /
            report["Total_Days"] * 100
        )

        percentages = report[
            "Attendance_Percentage"
        ].to_numpy()

        average = np.mean(percentages)

        highest = report.loc[
            report["Attendance_Percentage"].idxmax()
        ]

        lowest = report.loc[
            report["Attendance_Percentage"].idxmin()
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric("Average Attendance", f"{average:.2f}%")
        col2.metric(
            "Highest Attendance",
            f"{highest['Name']} ({highest['Attendance_Percentage']:.1f}%)"
        )
        col3.metric(
            "Lowest Attendance",
            f"{lowest['Name']} ({lowest['Attendance_Percentage']:.1f}%)"
        )

        st.divider()

        # Bar chart
        st.subheader("Student-wise Attendance")

        fig1, ax1 = plt.subplots()

        ax1.bar(
            report["Name"],
            report["Attendance_Percentage"]
        )

        ax1.set_xlabel("Students")
        ax1.set_ylabel("Attendance Percentage")
        ax1.set_title("Student Attendance Comparison")
        ax1.set_ylim(0, 100)

        plt.xticks(rotation=45)
        plt.tight_layout()

        st.pyplot(fig1)
        plt.close(fig1)

        # Pie chart
        st.subheader("Present vs Absent")

        status_counts = df["Status"].value_counts()

        fig2, ax2 = plt.subplots()

        ax2.pie(
            status_counts,
            labels=status_counts.index,
            autopct="%1.1f%%",
            startangle=90
        )

        ax2.set_title("Overall Attendance Distribution")

        st.pyplot(fig2)
        plt.close(fig2)

        # Daily attendance line chart
        st.subheader("Daily Attendance Trend")

        daily = df.groupby("Date")["Status"].apply(
            lambda x: (x == "Present").mean() * 100
        ).reset_index(name="Attendance_Percentage")

        fig3, ax3 = plt.subplots()

        ax3.plot(
            daily["Date"],
            daily["Attendance_Percentage"],
            marker="o"
        )

        ax3.set_xlabel("Date")
        ax3.set_ylabel("Attendance Percentage")
        ax3.set_title("Daily Attendance Trend")
        ax3.set_ylim(0, 100)

        plt.xticks(rotation=45)
        plt.tight_layout()

        st.pyplot(fig3)
        plt.close(fig3)

        # Download CSV
        st.divider()
        st.subheader("Download Attendance Data")

        csv_data = df.to_csv(
            index=False,
            date_format="%Y-%m-%d"
        ).encode("utf-8")

        st.download_button(
            label="Download Attendance CSV",
            data=csv_data,
            file_name="attendance_report.csv",
            mime="text/csv"
        )

    else:
        st.info("Add attendance records to see analytics.")
