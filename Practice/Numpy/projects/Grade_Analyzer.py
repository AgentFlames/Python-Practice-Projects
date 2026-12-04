import numpy as np
from tabulate import tabulate 

all_grades = np.array([[87,39,90], [81,65,47], [91,92,95], [74, 78, 83], [24, 40, 49], [35, 76, 89]])
student = ["Alex G", "Maria I", "John W", "Emanuel P", "Alan A", "Simon P"]
all_subject = ["maths", "english", "history"]
averages = np.round(np.mean(all_grades, axis=1),1)

def Student_Analyses():
    total_grade = np.sum(all_grades, axis = 1)

    for student_name, average, total in zip(student,averages,total_grade): 
            print(f"{student_name} : Average - {average} ; Total Marks : {total}" )

def Subject_average(): 
      subject_av = np.round(np.mean(all_grades,axis=0),1)
      for subjectav,subject in zip(subject_av, all_subject): 
            print(f"The class average for {subject} is {subjectav}")


def Failed_Grades(): 
    row_indicies, col_indicies = np.where(all_grades < 40)
    rows = []

    for row,col in zip(row_indicies, col_indicies): 
        rows.append([student[row], all_subject[col], all_grades[row,col]])
    print(tabulate(rows, headers=["Student","Subject", "Grade"], tablefmt="grid"))

def excelent_grade(): 
    row_indicies, col_indicies = np.where(all_grades >= 90)
    rows = []

    for row,col in zip(row_indicies, col_indicies): 
        rows.append([student[row], all_subject[col], all_grades[row,col]])
    print(tabulate(rows, headers=["Student","Subject", "Grade"], tablefmt="grid"))
        

def sort_students_average_grade(): 
    print('-'*40)
    sorted_grades = np.argsort(averages)[::-1]
    rows = []
    for index in sorted_grades: 
        rows.append([student[index], averages[index]])
    print(tabulate(rows, headers=["Student", "Average"], tablefmt="grid"))


def find_highest_student(): 
    highest_score = np.max(averages)
    index = np.argmax(averages)
    print(f"The student with the highest average is {student[index]} with an average score of {highest_score}")

def find_lowest_student(): 
    highest_score = np.min(averages)
    index = np.argmin(averages)
    print(f"The student with the lowest average is {student[index]} with an average score of {highest_score}")

def student_top_to_bottom(): 
    print('-'*40)
    sorted_grades = np.argsort(averages)[::-1]
    rows = []
    for rank, index in enumerate(sorted_grades,start=1): 
        rows.append([rank,student[index], averages[index]])

    print(tabulate(rows, headers=["Rank", "Student", "Average"], tablefmt="grid"))

def split_class(): 
    sorted_indices = np.argsort(averages)[::-1]

    groups = np.array_split(sorted_indices, 2)

    top_half = groups[0]
    bottom_half = groups[1]

    print("\n", "-"*20, "TOP HALF", "-"*20)
    for index in top_half: 
         print(f"Student : {student[index]} , Average : {averages[index]}")

    print("\n", "-"*20, "BOTTOM HALF", "-"*20)
    for index in bottom_half: 
         print(f"Student : {student[index]} , Average : {averages[index]}")

def status_fp(average_grade): 
     if average_grade < 40 : 
          return "FAIL"
     else: 
          return "PASS"

def class_report(): 
     print(f"{'-'*30} CLASS REPORT {'-'*30}")
     sorted_indicies = np.argsort(averages)[::-1]
     rows = []
     for rank, index in enumerate(sorted_indicies,start=1): 
        rows.append([rank,student[index], averages[index], status_fp(averages[index])])

    
     print(tabulate(rows, headers=["Rank", "Student", "Average","Status"], tablefmt="grid"))

class_report()