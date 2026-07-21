school = {
    "john" : ("monday" , "tuesday" , "wednesday" , "thursday" , "friday"),
    "emily" : ("tuesday" , "wednesday" , "friday"),
    "chloe" : ("monday" , "tuesday" , "wednesday" , "thursday"),
    "mia" : ("monday" , "wednesday" , "thursday" , "friday"),
    "allison" : ("wednesday" , "thursday" , "friday"),
    "zach" : ( "tuesday" , "wednesday" , "friday"),
    }

dotw = {"monday" , "tuesday" , "wednesday" , "thursday" , "friday"}

for student,days in school.items():
    print(f"{student} attended {len(days)} days this week")

stud1 = input("Enter a student's name: ")
stud2 = input("Enter another student's name: ")

print(f"they both attended these days :{set(set(school[stud1]) & set(school[stud2]))}")