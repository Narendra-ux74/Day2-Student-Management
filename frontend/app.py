
import streamlit as st
import httpx

# FastAPI backend URL
API_URL = "http://127.0.0.1:8000"

# Page configuration
st.set_page_config(
    page_title="Student Management",
    page_icon="🎓"
)

st.title("🎓 Student Management System")

# Function to get all students
def get_students():

    try:
        response = httpx.get(
            f"{API_URL}/students",
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except httpx.HTTPError as e:
        st.error(f"Unable to fetch students: {e}")
        return []


# Function to add a student
def add_student(name, age, course, email):

    data = {
        "name": name,
        "age": age,
        "course": course,
        "email": email
    }

    try:
        response = httpx.post(
            f"{API_URL}/students",
            json=data,
            timeout=10
        )

        response.raise_for_status()

        st.success("Student added successfully!")

    except httpx.HTTPStatusError as e:
        st.error(f"Error: {e.response.text}")

    except httpx.HTTPError as e:
        st.error(f"Backend connection error: {e}")


# Function to update a student
def update_student(student_id, name, age, course, email):

    data = {
        "name": name,
        "age": age,
        "course": course,
        "email": email
    }

    try:
        response = httpx.put(
            f"{API_URL}/students/{student_id}",
            json=data,
            timeout=10
        )

        response.raise_for_status()

        st.success("Student updated successfully!")

    except httpx.HTTPStatusError as e:
        st.error(f"Error: {e.response.text}")

    except httpx.HTTPError as e:
        st.error(f"Backend connection error: {e}")


# Function to delete a student
def delete_student(student_id):

    try:
        response = httpx.delete(
            f"{API_URL}/students/{student_id}",
            timeout=10
        )

        response.raise_for_status()

        st.success("Student deleted successfully!")

    except httpx.HTTPStatusError as e:
        st.error(f"Error: {e.response.text}")

    except httpx.HTTPError as e:
        st.error(f"Backend connection error: {e}")


# Navigation
menu = st.sidebar.selectbox(
    "Select Operation",
    ["View Students", "Add Student", "Update Student", "Delete Student"]
)


# VIEW STUDENTS
if menu == "View Students":

    st.subheader("All Students")

    students = get_students()

    if students:
        st.dataframe(students, use_container_width=True)
    else:
        st.info("No students found.")


# ADD STUDENT
elif menu == "Add Student":

    st.subheader("Add New Student")

    with st.form("add_student_form"):

        name = st.text_input("Student Name")
        age = st.number_input("Age", min_value=1, step=1)
        course = st.text_input("Course")
        email = st.text_input("Email")

        submitted = st.form_submit_button("Add Student")

        if submitted:

            if name and course and email:
                add_student(name, age, course, email)
            else:
                st.warning("Please fill all fields.")


# UPDATE STUDENT
elif menu == "Update Student":

    st.subheader("Update Student Details")

    students = get_students()

    if students:

        student_ids = [s["id"] for s in students]

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        selected_student = next(
            s for s in students if s["id"] == selected_id
        )

        with st.form("update_student_form"):

            name = st.text_input(
                "Name",
                value=selected_student["name"]
            )

            age = st.number_input(
                "Age",
                min_value=1,
                value=selected_student["age"]
            )

            course = st.text_input(
                "Course",
                value=selected_student["course"]
            )

            email = st.text_input(
                "Email",
                value=selected_student["email"]
            )

            submitted = st.form_submit_button("Update Student")

            if submitted:

                if name and course and email:
                    update_student(
                        selected_id,
                        name,
                        age,
                        course,
                        email
                    )
                else:
                    st.warning("Please fill all fields.")

    else:
        st.info("No students available to update.")


# DELETE STUDENT
elif menu == "Delete Student":

    st.subheader("Delete Student")

    students = get_students()

    if students:

        student_ids = [s["id"] for s in students]

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        if st.button("Delete Student"):

            delete_student(selected_id)

    else:
        st.info("No students available to delete.")
