# Lesson 1 : nested conditional statements
# actvity 1 : ask the user whether he is medically fit to take exam. if yes then print that he is allowed to take the exam. if not then ask his attendance percentage. if percentage is greater then equal to 75 then he is allowed otherwise not
# fitness_response = input("Type yes if you are medically fit to take the exam else type no: ")

# if fitness_response == "yes":
#     print("You can take the exam")

# elif fitness_response == "no":
#     attendance = int(input("Enter your attendance percentage rate: "))
#     if attendance >= 75:
#         print("You can take the exam")

#     else:
#         print("you cant take the exam")

# else:
#     print("invalid answer")

# activity 2 :

# vehicle_type = input("Choose a vehicle type (motorcycle or car): ")

# if vehicle_type == "car":
#     car_type = input("Choose a type of car(suv,sports,sedan): ")

#     if car_type =="suv":
#         print("You have chosen SUV car")

#     elif car_type =="sports":
#         print("You have chosen sports car")

#     elif car_type =="sedan":
#         print("You have chosen sedan car")

#     else:
#         print("invalid car type")

# elif vehicle_type == "motorcycle":
#     motorcycle_type = input("Choose a type of motorcycle (sports,cruiser,standard): ")

#     if motorcycle_type =="cruiser":
#         print("You have chosen cruiser motorcycle")

#     elif motorcycle_type =="sports":
#         print("You have chosen sports motorcycle")

#     elif motorcycle_type =="standard":
#         print("You have chosen standard motorcycle")

#     else:
#         print("invalid motorcycle type")


# else:
#     print("Invalid Vehicle")

# lesson 2 - loops
# activity 1: demonstration of for loop
# for i in range(5):
#     print("hello")

# for i in range(1,10):
#     print(i)
    
# activity 2 :ask a natural number from the user and print the sum of the natural numbers till that number
# num = int(input("Enter a natural number: "))
# sum = 0

# for i in range(1,(num+1)):
#     sum = sum+i

# print(sum)

# activity 3: ask a natural number from the user and print all the natural numbers till 1 starting from the entered natural number

# num = int(input("Enter a natural number: "))
# for i in range(num,0,-1):
#     print(i)

#lesson 3 - while loops
#activity 1 - print from 1 to 10 using while loop

# i = 1
# while i <=10:
#     print(i)
#     i = i+1

# actvity 2 - create an infinite loop using while loop
# while True:
#     print("this goes on and on")

#actvity 3 - ask a 3-digit number from the user and check for the number being an armstrong number or not. Print an appropriate message. examples of arstrong numbers are 153, 370, 371, 407

# num = int(input("Enter a 3 digit number: "))

# backup = num

# sum = 0 
# while num >0 :
#     last_digit= num %10
#     sum = sum+ last_digit**3
#     num = num // 10 


# if backup == sum:
#     print("It is an armstrong number")

# else:
#     print("It is not an armstrong number")

#Lesson 4 - Nested Loops
#actvity 1 - check if the given number has a factor other than 1 and itself

# num = 24

# for i in range (2,num):
#     if num%i==0:
#         print("yes there is factors other than 1 and itself is found")

#         break

# else: #this is the else of for.this else works only if the for loop in not terminated by a break statement.
#     print("no factor other than 1 and itself have been found ")

# activity 2- take two natural numbers from the user and print all the prime numbers starting from the entered first number till the entered second number

# n1 = int(input("Enter the starting natural number: "))
# n2 = int(input("Enter the ending natural number: "))

# for num in range (n1,n2+1):
#     for i in range(2,num):
#         if num % i==0:
#           break

#     else: 
#         print(num)
           

        

# lesson 5- patterns
# activity 1 - printing without going to the next line
# print(1,end = "")
# print(2)
# print(3)
# print()
# print(4)

# actvity 2 - Floyd's triangle
# rows = int(input("Enter the amount of rows in the Floyd's Triangle: "))
# f = 1

# for r in range(1,rows+1):
#      for c in range(1,r+1):
#         print(f, end = " ")
#         f= f+1

#      print()

# lesson 6 - introduction to turtle
# activity 1 - make the turtle draw a square
# import turtle
# screen = turtle.Screen()
# screen.setup(width = 600, height = 600)

# t = turtle.Turtle()

# for i in range(4):
#   t.forward(100)
#   t.right(120)

# turtle.done()

