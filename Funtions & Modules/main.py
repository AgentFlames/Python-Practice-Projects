# lesson 1 - functions
# activity 1 - demonstration of functions

# def my_first_function():
#     print("This is my First Function")

# my_first_function()

# lesson 2 - arguments
# actvity 1 - define a function takes in a number as an argument. and then prints the double of that number

# def double(x):
#     result = 2 * x
#     print(result)

# num = int(input("Enter a number: "))

# double(num)

# activity 2 - define a function takes in a number as an argument. and then returns the double of that number

# def double(x):
#     result = 2 * x
#     return result

# num = int(input("Enter a number: "))
# answer = double(num)
# print(answer)

# lesson 3 - keywords
# activity 1 - write a function called check_prime. this function should take in a number as an argument. this function should return True if the number is prime, and False otherwise

# def check_prime(x):

#     for i in range (2,x):
#         if x%i==0:
#             return False
            

#     else: 
#         return True

# print(check_prime(10))

# activity 2 - recursive function (function that calls itself until a condition is met (called the base case))

# def countdown(n):
#     if n <= 0:
#         print("timesub")

#     else:
#         print(n)
#         countdown(n-1)

# countdown(5)
    

# activity 3 - find factorial using recursion

# def factorial(n):
#     if n==0:
#         return 1 
#     else:
#         return n * factorial(n-1)

# print(factorial(4))

# lesson 4 -exception handling
# activity 1 - ask the user to enter their age. if the age is 18 or more, print "You are an adult", otherwise print "You are a minor". if the user enters a non-numeric value, print "Error: Please enter a valid number!"
# try:
#     age = int(input("enter your age: "))

#     if age >= 18:
#         print("You are an adult ! ")
#     elif age < 18:
#         print("You are a minor")
# except ValueError: #Only works when a "ValueError" occurs in try 
#     print("Error: Enter a Valid Number")

# print("Remaining code......")

# activity 2 - this activity is almost the same as activity 1, but here you have to keep asking the user to enter their age until they enter a valid number


# while True:
#     try:
#         age = int(input("enter your age: "))

#         if age >= 18:
#                 print("You are an adult ! ")

#         elif age < 18:
#                 print("You are a minor")
#         break
#     except ValueError: 
#             print("Error: Enter a Valid Number")
            

# print("Remaining code......")

# lesson 5 - random and math module

# activity 1 - demonstration of random module
# import random
# n = random.randint(1,10)
# print(n)

# actvity 2 - rock, paper scissors vs computer

# import random

# player_choice = int(input("Enter 1 for rock 2 for paper or 3 for scissors: "))
 

# if player_choice == 1:
#     print("your choice paper: rock")
#     player_choice = "ROCK"

# elif player_choice == 2: 
#     print("your choice : paper")
#     player_choice = "PAPER"

# elif player_choice == 3:
#     print("your choice: scissors")
#     player_choice = "SCISSORS"

# computer_choice = random.randint(1,3)

# if computer_choice == 1:
#     print("computer choice paper: rock")
#     computer_choice = "ROCK"

# elif computer_choice == 2: 
#     print("computer choice : paper")
#     computer_choice = "PAPER"

# elif computer_choice == 3:
#     print("computer choice: scissors")
#     computer_choice = "SCISSORS"



# if computer_choice == player_choice:
#     print("Its a draw")

# elif computer_choice == "ROCK" and player_choice == "SCISSORS":
#     print("computer wins")

# elif computer_choice == "PAPER" and player_choice == "ROCK":
#     print("computer wins ")

# elif computer_choice == "SCISSORS" and player_choice == "PAPER":
#     print("computer wins ")

# elif player_choice == "ROCK" and computer_choice == "SCISSORS":
#     print("player wins")

# elif player_choice == "PAPER" and computer_choice == "ROCK":
#     print("player wins ")

# elif player_choice == "SCISSORS" and computer_choice == "PAPER":
#     print("player wins ")


# activity 3 - demonstration of math module

# import math

# num = round(math.sqrt(190),2)
# print(num)

# f = math.floor(-3.8)
# print(f)

# c = math.ceil(-3.8)
# print(c)

# lcm = math.lcm(13,7)
# print(lcm)

# lesson 6 - datetime and calendar module
# activity 1 - demonstration of datetime module

# import datetime
# now = datetime.datetime.today()
# print(now)
# print(type(now))

# print("Current Year:", now.year)
# print("Current month:", now.month)
# print("Current day:", now.day)
# print("Current hour:", now.hour)
# print("Current minute:", now.minute)
# print("Current Second:", now.second)
# print("Current Microsecond:", now.microsecond)

"""# actvity 2 - print a random date within the range from start date to end date"""
# OOPS  - object oriented programming


# activity 3 - check for a year to be leap year or not, using calendar module
# import calendar

# year = int(input("Enter a year: "))
# isleap = calendar.isleap(year)

# if isleap:
#     print("It is a leap year")

# else:
#     print("It is not a leap year")

# calendar
