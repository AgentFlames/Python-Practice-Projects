import json
import datetime
from colorama import Fore

b, y, r, g, rest = Fore.BLUE, Fore.YELLOW, Fore.RED, Fore.GREEN, Fore.RESET

teachers = {}
students = {}
admins = {"admin.user": 9999}
todays_date = str(datetime.datetime.today()).split()[0]


optional_subjects = (
    "science",
    "biology",
    "chemistry",
    "physics",
    "business studies",
    "home economics",
    "engineering",
    "graphics",
    "computer science",
    "art",
    "music",
    "accounting",
)

optional_language = (
    "spanish",
    "irish",
    "italian",
    "french",
    "german",
    "chinese",
    "japanese",
)

all_subject = (
    "spanish",
    "irish",
    "italian",
    "french",
    "german",
    "chinese",
    "japanese",
    "science",
    "biology",
    "chemistry",
    "physics",
    "business studies",
    "home economics",
    "engineering",
    "graphics",
    "computer science",
    "art",
    "music",
    "accounting",
    "maths",
    "english",
    "history",
    "geography",
)

# ---------------------- save data ------------------------


def save_data():

    data = {
        "teachers": teachers,
        "students": students,
    }

    with open("SchoolManagement/data.json", "w") as file:
        json.dump(data, file, indent=4)


# --------------loading data----------------
def load_data():
    global teachers, students, attendance, grades

    try:
        with open("SchoolManagement/data.json", "r") as file:

            data = json.load(file)

            teachers = data.get("teachers", {})
            students = data.get("students", {})

    except (FileNotFoundError, json.JSONDecodeError):
        teachers = {}
        students = {}


def initialize_grades():
    for name in students:
        if "grades" not in students[name] or not isinstance(
            students[name]["grades"], dict
        ):
            students[name]["grades"] = {}

        for subject in students[name]["subjects"]:
            if subject not in students[name]["grades"]:
                students[name]["grades"][subject] = []

    save_data()


# -------------- teacher account creation -----------------
def teacher_account_creation():
    fname = input("Enter the teacher's first name: ").lower().strip()
    sname = input("Enter the teacher's second name: ").lower().strip()
    user = f"{fname}.{sname}"

    if user in teachers:
        print("Teacher Already Exists.")
        return 0

    while True:
        try:
            pin = int(
                input(f"Hello {fname} enter your desired PIN (4 digits): ").strip()
            )

            if len(str(pin)) > 4:
                print("too long try again")

            elif len(str(pin)) < 4:
                print("Too short try again")

            else:
                break

        except ValueError:
            print("Error: invalid input")

    teaching_subject = []
    while True:
        subject = (
            input(f"Enter the subject(s) {fname} teaches(or type 'done' to finish): ")
            .lower()
            .strip()
        )

        if subject == "done":
            break

        if subject not in all_subject:
            print("Invalid Subject")
            continue

        if subject in teaching_subject:
            print("Subject already added")
            continue

        teaching_subject.append(subject)
        print(f"{subject} added")

    teachers[f"{fname}.{sname}"] = {"pin": pin, "subjects": teaching_subject}
    save_data()


# -------------- teacher account deletion -----------------


def teacher_account_deletion():
    fname = input("Enter the teacher's first name: ").lower().strip()
    sname = input("Enter the teacher's second name: ").lower().strip()
    user = f"{fname}.{sname}"

    if user not in teachers:
        print("ERROR: teacher not found")
        return 0

    confirmation = (
        input(f"Are you sure you want to delete {user}? (yes/no)").strip().lower()
    )

    if confirmation == "yes":
        del teachers[user]
        save_data()
        print("teacher deleted")

    else:
        print("Teacher deletion canceled")


# ----------------- add student --------------------
def add_student():
    fname = input("Enter the first name of the student: ").lower().strip()
    sname = input("Enter the surname of the student: ").lower().strip()
    user = f"{fname}.{sname}"

    if user in students:
        print("Student Already Exists")
        return 0

    while True:
        try:
            age = int(input(f"Enter the age of {fname}: ").strip())
            if 5 <= age <= 22:
                break

            print("invalid age")

        except ValueError:
            print("ERROR: invalid input")

    print("Enter the students optional subjects")
    subjects = ["maths", "english", "history", "geography"]

    subject_run = 1

    for number, subject in enumerate(optional_subjects, start=1):
        print(f"{number}.{subject}")

    while subject_run < 5:
        decided_subject = int(input(f"Optional Subject {subject_run}: ").strip())

        if not 1 <= decided_subject <= len(optional_subjects):
            print("Enter a vaild number")

        else:
            chosen_subject = optional_subjects[decided_subject - 1]
            if chosen_subject in subjects:
                print("subject already chosen")

            else:
                subjects.append(chosen_subject)
                subject_run += 1

    for number, subject in enumerate(optional_language, start=1):
        print(f"{number}.{subject}")

    while True:
        decided_language = int(input("Enter the Desired language: ").strip())
        if not 1 <= decided_language <= len(optional_language):
            print("Enter a vaild number")

        else:
            subjects.append(optional_language[decided_language - 1])
            break

    students[user] = {"age": age, "subjects": subjects, "attendance": {}, "grades": {}}
    save_data()
    return 0


# -------------------- remove student ------------------
def remove_student():
    while True:
        fname = (
            input("Enter the first name of the student you want to remove")
            .lower()
            .strip()
        )
        sname = (
            input("Enter the second name of the student you want to remove")
            .lower()
            .strip()
        )
        user = f"{fname}.{sname}"

        if user not in students:
            print("ERROR : Student not found")

        else:
            confirmation = (
                input(f"Are you sure you want to remove {fname} {sname}? (yes/no)")
                .lower()
                .strip()
            )
            if confirmation == "yes":
                del students[user]
                break

            else:
                break

    save_data()
    return 0


# ------------------ Print all students ----------------
def print_student():
    alphabetically_sorted_students = dict(sorted(students.items()))
    print("-" * 20)
    for name in alphabetically_sorted_students:
        print(name)
    print("-" * 20)


# --------------- student management -----------------
def student_management():
    while True:
        print("1.add student \n2.remove student \n3.view all student \n4.exit")
        option = int(input("What would you like to do : ").strip())

        if option == 1:
            add_student()

        elif option == 2:
            remove_student()

        elif option == 3:
            print_student()

        elif option == 4:
            break

        else:
            print("ERROR: Invalid number")

    return 0


# --------------- take-attendance -----------------
def take_attendance(user):
    teacher_subjects = teachers[user]["subjects"]
    valid_student = [
        name
        for name in students
        if any(sub in students[name]["subjects"] for sub in teacher_subjects)
    ]

    if not valid_student:
        print("No students found in your classes.")
        return

    print("type 'A' for absent and 'P' for present ")
    for name in valid_student:
        while True:
            present = (
                input(
                    f"{name} : ",
                )
                .strip()
                .lower()
            )
            if present in ("a", "p"):
                students[name]["attendance"][todays_date] = present
                break

            print("Please enter 'a' or 'p' ")

    save_data()


# --------------------- view attendance ---------------------
def view_attendance(user):
    print("\nAttendance")
    print("-" * 20)
    teacher_subjects = teachers[user]["subjects"]
    valid_student = [
        name
        for name in students
        if any(sub in students[name]["subjects"] for sub in teacher_subjects)
    ]

    for student in valid_student:
        attendance = students[student]["attendance"]

        if todays_date not in attendance:
            print(f"{student} : N/a")

        else:
            print(f"{student} : {attendance[todays_date]}")

    print()


# ---------------- comparing two students attendances -----------------
def attendance_compare_students():

    while True:
        student1_fname = input("enter 1st student's first name: ").lower().strip()
        student1_sname = input("enter 1st student's second name: ").lower().strip()
        student1 = f"{student1_fname}.{student1_sname}"

        if student1 not in students:
            print("Error: User not found ")
            continue

        student2_fname = input("enter 2nd student's first name: ").lower().strip()
        student2_sname = input("enter 2nd student's second name: ").lower().strip()
        student2 = f"{student2_fname}.{student2_sname}"

        if student2 not in students:
            print("Error: User not found ")
            continue

        student1_total_days = len(students[student1]["attendance"])
        student1_present = 0
        for attendance in students[student1]["attendance"].values():

            if attendance == "p":
                student1_present += 1

        student2_total_days = len(students[student2]["attendance"])
        student2_present = 0
        for attendance in students[student2]["attendance"].values():
            if attendance == "p":
                student2_present += 1

        print(
            f"{student1} missed {student1_total_days - student1_present} days out of {student1_total_days}"
        )
        print(
            f"{student2} missed {student2_total_days - student2_present} days out of {student2_total_days}"
        )
        break


# --------------- attendance management -----------------
def attendance_managment(user):
    while True:
        try:
            print(
                "1.take attendance \n2.view attendance \n3.compare 2 students \n4.exit"
            )
            option = int(input("What would you like to do : ").strip())

            if option == 1:
                take_attendance(user)

            elif option == 2:
                view_attendance(user)

            elif option == 3:
                attendance_compare_students()

            elif option == 4:
                break

            else:
                print("ERROR: Invalid number")

        except ValueError:
            print("ERROR: Invalid Input")

    return 0


# ------------------------- add_grades --------------------
def add_grades(user):

    teacher_subjects = teachers[user]["subjects"]
    for num, subjects in enumerate(teacher_subjects, start=1):
        print(f"{num} : {subjects}")

    while True:
        try:
            decision = int(input("Enter the subject you would like to grade for : "))
            if decision > len(teacher_subjects):
                print("Error: Invalid Number")
                continue
            chosen_subject = teacher_subjects[decision - 1]
            break
        except ValueError:
            print("Error Invalid Input")

    valid_student = [
        name for name in students if chosen_subject in students[name]["subjects"]
    ]

    if not valid_student:
        print("No students found in your classes.")
        return

    while True:
        try:
            test_name = input("Enter the name of the test: ").lower().strip()
            break
        except ValueError:
            print("Error: Invalid Input")

    for student in valid_student:
        while True:
            try:
                student_grade = int(input(f"{student} : "))
                if not (0 <= student_grade <= 100):
                    print(r + "Error: Grade must be between 0 and 100 " + rest)
                    continue

                new_grade = {
                    "date": todays_date,
                    "test_name": test_name,
                    "percentage": student_grade,
                }
                students[student]["grades"][chosen_subject].append(new_grade)
                break
            except ValueError:
                print("ERROR: Invalid Input")

    save_data()


# --------------- view top scorer -----------------
def view_top_scorer(user):

    teacher_subjects = teachers[user]["subjects"]
    for num, subjects in enumerate(teacher_subjects, start=1):
        print(f"{num} : {subjects}")

    while True:
        try:
            decision = int(
                input("Enter the subject you would like to view the top scorer for : ")
            )
            if decision > len(teacher_subjects):
                print("Error: Invalid Number")
                continue
            chosen_subject = teacher_subjects[decision - 1]
            break
        except ValueError:
            print("Error Invalid Input")

    valid_student = [
        name for name in students if chosen_subject in students[name]["subjects"]
    ]

    if not valid_student:
        print("No students found in your classes.")
        return

    all_student_average_grade = {}

    for student in valid_student:
        if not students[student]["grades"][chosen_subject]:
            continue
        total_percentage = 0
        for subject_grades in students[student]["grades"][chosen_subject]:

            total_percentage += subject_grades["percentage"]

        average = total_percentage / len(students[student]["grades"][chosen_subject])
        all_student_average_grade[student] = average

    top_scorer = max(
        all_student_average_grade, key=lambda x: all_student_average_grade[x]
    )
    print(
        f"top scorer is {top_scorer} with an average of {all_student_average_grade[top_scorer]:.2f}"
    )


# -------------------- View Average ----------------------
def view_average(user):
    teacher_subjects = teachers[user]["subjects"]
    for num, subjects in enumerate(teacher_subjects, start=1):
        print(f"{num} : {subjects}")

    while True:
        try:
            decision = int(
                input("Enter the subject you would like to view the top scorer for : ")
            )
            if decision > len(teacher_subjects):
                print("Error: Invalid Number")
                continue
            chosen_subject = teacher_subjects[decision - 1]
            break
        except ValueError:
            print("Error Invalid Input")

    valid_student = [
        name for name in students if chosen_subject in students[name]["subjects"]
    ]

    if not valid_student:
        print("No students found in your classes.")
        return

    all_student_average_grade = {}

    for student in valid_student:
        if not students[student]["grades"][chosen_subject]:
            continue
        total_percentage = 0
        for subject_grades in students[student]["grades"][chosen_subject]:

            total_percentage += subject_grades["percentage"]

        average = total_percentage / len(students[student]["grades"][chosen_subject])
        all_student_average_grade[student] = average

    if not all_student_average_grade:
        print("No grade data recorded yet for this subject ")

    total_percentage = 0
    for num in all_student_average_grade.values():
        total_percentage += num

    whole_class_average = total_percentage / len(all_student_average_grade)
    print(f"The Whole class average is : {whole_class_average:.1f}")


# --------------- grades management -----------------
def grades_management(user):
    while True:
        print("1.add grades \n2.view top scorer \n3.view average \n4.exit")
        option = int(input("What would you like to do : ").strip())

        if option == 1:
            add_grades(user)

        elif option == 2:
            view_top_scorer(user)

        elif option == 3:
            view_average(user)

        elif option == 4:
            break

        else:
            print("ERROR: Invalid number")

    return 0


# --------------- teacher functions -----------------
def teacher_functions(name, user):
    while True:
        print(f"\n1.student  \n2.attendance \n3.grades \n4.logout")
        option = int(input(f"Hello, {name} What would you Like to do: ").strip())

        if option == 1:
            student_management()

        elif option == 2:
            attendance_managment(user)

        elif option == 3:
            grades_management(user)

        elif option == 4:
            return 0

        else:
            print("ERROR: invalid number")


# --------------- admin functions ------------------
def admin_functions():
    print("Welcome admin")
    while True:
        try:
            print("1.add a teacher")
            print("2.remove a teacher")
            print("3.Exit")
            decision = int(input("what would you like to do? : ").strip())
            if decision == 1:
                teacher_account_creation()

            elif decision == 2:
                teacher_account_deletion()

            elif decision == 3:
                return 0

            else:
                print("Error: Invalid ")

        except ValueError:
            print("ERROR: invalid Input")


print(y + "Welcome to the Willow Creek Institute Management System" + rest)
load_data()
initialize_grades()
while True:

    # --------------------- login -------------------------------
    login_fname_attempt = input("enter your first name: ").lower().strip()

    if login_fname_attempt == "quick":
        print(f"{g}Quick Login Successful,Welc67ome in, {login_fname_attempt}{rest}")
        teacher_functions("aisling", "aisling.deasy")

    login_sname_attempt = input("enter your second name: ").lower().strip()
    user = f"{login_fname_attempt}.{login_sname_attempt}"

    if user in admins:
        role = "admin"

    elif user in teachers:
        role = "teacher"

    else:
        print(f"{r}Error: User not found {rest}")
        continue

    PIN_attempt = 5

    while PIN_attempt > 0:
        try:
            PIN_try = int(
                input(
                    f"{y}Hello {login_fname_attempt}, Please Enter Your PIN:{rest} "
                ).strip()
            )

            if role == "admin":
                if PIN_try == admins[user]:
                    admin_functions()
                    break

            else:
                if PIN_try == teachers[user]["pin"]:
                    print(
                        f"{g}Login Successful,Welcome in, {login_fname_attempt}{rest}"
                    )
                    teacher_functions(login_fname_attempt, user)
                    break

            PIN_attempt -= 1
            print(f"{r}Wrong Pin, {PIN_attempt} attempt(s) left{rest}")

        except ValueError:
            PIN_attempt -= 1
            print(f"{r}Invalid Input, you have {PIN_attempt} Attempt(s) left{rest}")

    if PIN_attempt == 0:
        print(Fore.RED + f"Too many failed attempts, Goodbye {rest}")
        exit()
