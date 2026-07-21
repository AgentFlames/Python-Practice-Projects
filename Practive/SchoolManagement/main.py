import json
teachers = {}
students = {}
admins = {"admin.user" : 9999}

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
    "accounting"
)

optional_language = (
    "spanish",
    "irish",
    "italian",
    "french",
    "german",
    "chinese",
    "japanese"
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
    "french",
    "spanish",
    "accounting",
    "maths", 
    "english", 
    "history", 
    "geography"
)

#---------------------- save data ------------------------

def save_data(): 
    
    data = {
        "teachers" : teachers,
        "students" : students,
    }

    with open("SchoolManagement/data.json", "w") as file:
        json.dump(data, file, indent=4)

#--------------loading data----------------
def load_data():
    global teachers,students,attendance,grades

    try: 
        with open("SchoolManagement/data.json", "r") as file:

            data = json.load(file)

            teachers = data.get("teachers", {})
            students = data.get("students", {})

    except (FileNotFoundError, json.JSONDecodeError):
        teachers = {}
        students = {}



# -------------- teacher account creation -----------------
def teacher_account_creation():
    fname = input("Enter the teacher's first name: ").lower().strip()
    sname = input("Enter the teacher's second name: ").lower().strip()
    user =  f"{fname}.{sname}" 

    if user in teachers:
        print("Teacher Already Exists.")
        return 0 
    
    while True:
        try:
            pin = int(input(f"Hello {fname} enter your desired PIN (4 digits): ").strip())

            if len(str(pin)) > 4:
                print("too long try again")

            elif len(str(pin)) < 4 :
                print("Too short try again")

            else:
                break

        except ValueError:
            print("Error: invalid input")
    
    teaching_subject = []
    while True: 
        subject = input(f"Enter the subject(s) {fname} teaches(or type 'done' to finish): ").lower().strip()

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
            

    teachers[f"{fname}.{sname}"] = {
        "pin" : pin ,
            "subjects":  teaching_subject}
    save_data()


# -------------- teacher account deletion -----------------

def teacher_account_deletion():
    fname = input("Enter the teacher's first name: ").lower().strip()
    sname = input("Enter the teacher's second name: ").lower().strip()
    user = f"{fname}.{sname}"

    if user not in teachers:
        print("ERROR: teacher not found")
        return 0 
    
    confirmation = input(f"Are you sure you want to delete {user}? (yes/no)").strip().lower()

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
            if 5 <= age <= 25:
                break

            print("invalid age")

        except ValueError:
            print("ERROR: invalid input")


    print("Enter the students optional subjects")
    subjects = ["maths", "english" , "history", "geography" ]

    subject_run = 1

    for number,subject in enumerate(optional_subjects,start = 1 ):
        print(f"{number}.{subject}")

    while subject_run <5:
        decided_subject = int(input(f"Optional Subject {subject_run}: ").strip())

        if not 1 <= decided_subject <= len(optional_subjects) : 
            print("Enter a vaild number")

        else:
            chosen_subject = optional_subjects[decided_subject-1]
            if chosen_subject in subjects:
                print("subject already chosen")

            else: 
                subjects.append(chosen_subject)
                subject_run += 1 

    for number,subject in enumerate(optional_language,start = 1 ):
        print(f"{number}.{subject}")

    
    while True:
        decided_language = int(input("Enter the Desired language: ").strip())
        if not 1 <= decided_language <= len(optional_language): 
                print("Enter a vaild number")

        else: 
            subjects.append(optional_language[decided_language-1])
            break
    
    students[user] = {
                    "age" : age,
                    "subjects" : subjects,
                    "attendance": {},
                    "grades" : {} 
                    }
    save_data()
    return 0 

#-------------------- remove student ------------------
def remove_student():
    while True:
        fname = input("Enter the first name of the student you want to remove").lower().strip()
        sname = input("Enter the second name of the student you want to remove").lower().strip()
        user = f"{fname}.{sname}"

        if user not in students:
            print("ERROR : Student not found")

        else: 
            confirmation = input(f"Are you sure you want to remove {fname} {sname}? (yes/no)").lower().strip()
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
    print("-" *20)
    for name in alphabetically_sorted_students:
        print(name)
    print("-"*20)
        

    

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


# --------------- attendance management -----------------
# def attendance_managment():
#     while True:
#         print("1.take attendance \n2.view attendance \n3.compare 2 students \n4.exit")
#         option = int(input("What would you like to do : ").strip())

#         if option == 1:

#         elif option == 2:

#         elif option == 3:

#         elif option == 4:
#             break

#         else:
#             print("ERROR: Invalid number")

#     return 0 

# --------------- grades management -----------------
# def grades_management():
#     while True:
#         print("1.add grades \n2.view top scorer \n3.view average \n4.exit")
#         option = int(input("What would you like to do : ").strip())

#         if option == 1:

#         elif option == 2:

#         elif option == 3:

#         elif option == 4:
#             break

#         else:
#             print("ERROR: Invalid number")

#     return 0


# --------------- teacher functions -----------------
def teacher_functions(name): 
    while True: 
        print(f"\n1.student  \n2.attendance \n3.grades \n4.logout")
        option = int(input(f"Hello, {name} What would you Like to do: ").strip())

        if option == 1:
            student_management()
        
        # elif option == 2:
        #     attendance_managment()
        
        # elif option == 3:
        #     grades_management()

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

        
print("Welcome to the Willow Creek Institute Management System")
load_data()
while True:
    # --------------------- login -------------------------------
    login_fname_attempt = input("enter your first name: ").lower().strip()
    login_sname_attempt = input("enter your second name: ").lower().strip()
    user = f"{login_fname_attempt}.{login_sname_attempt}"

    if user in admins:
        role = "admin"

    elif user in teachers:
        role = "teacher"

    else:
        print("Error: User not found ")
        continue

    PIN_attempt = 5

    while PIN_attempt > 0 :
        try:
            PIN_try = int(input(f"Hello {login_fname_attempt}, Please Enter Your PIN: ").strip())

            if role == "admin": 
                if PIN_try == admins[user]:
                    admin_functions()
                    break

            else: 
                if PIN_try == teachers[user]["pin"]:
                    print(f"Welcome in, {login_fname_attempt}")
                    teacher_functions(login_fname_attempt)
                    break

            PIN_attempt -= 1
            print(f"Wrong Pin, {PIN_attempt} attempt(s) left")

            
        except ValueError:
            PIN_attempt -= 1 
            print(f"Invalid Input, you have {PIN_attempt} Attempt(s) left")

    if PIN_attempt == 0:    
        print("Too many failed attempts, Goodbye")
        exit()

    

