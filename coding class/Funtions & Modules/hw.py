# lesson 1 - define a function called my_second_function. this function should print "this is my second function" when called. call this function outside of its definition

# def my_second_function():
#     print("this is my second function")

# my_second_function()



# lesson 2 - define a function that finds the circumference of a circle. The function should take in the radius of the circle as an argument. and then the function should return that circumference value rounded to 2 decimal places

# import math
# def circumference(r):
#    c = 2  * math.pi * r
#    c = round(c,2)
#    return c

# radius = float(input("Enter the radius of the circle: "))
# print(circumference(radius))

# lesson 3 
# Hw 1 - write a function called check_prime. this function should take in a number as an argument. this function returns True if the number is prime, and returns False otherwise. call this function again and again until a prime number is entered by the user. no need to use recursion here

# def check_prime(x):
    
#     for i in range (2,x):
#         if x%i==0:
#             return False
#     else: 
#         return True
    
# while True:
#     num = int(input("Enter a number: "))
#     if check_prime(num):
#         print("You printed a Prime Number")
#         break

#     else:
#         print("Not a prime number")


# Hw 2- take a natural number from user. print the sum of all natural numbers from 1 till the entered natural number. use recursion to find the sum

# def sum(n):
#     if n == 1:
#         return 1
    
#     return n + sum(n - 1)

# num = int(input("Enter a number: "))
# print(sum(num))

# lesson 4 - read about generic exception handling in google. demonstrate this in next class

# try: 
#     adsfkaskdfjasjkf

# except:
#     print("Error")


# lesson 5 - use appropriate function from the math module to find the cube root of a given number. use google/claude

# import math
# num = int(input("Enter a number: "))
# cbrt = math.cbrt(num)
# print(cbrt)

# only to do after done oop
""" # lesson 6 
# HW1 - ask the user to enter a date in dd/mm/yyyy format and print the day of the week

# HW2 - print a random time (HH:SS) within the range from start time (HH:SS) to end time (HH:SS)"""

