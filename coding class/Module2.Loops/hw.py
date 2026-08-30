# lesson 1 - nested conditional statements 
# Q. design a voter eligibility checking system. First the system should ask the person whether he is the country's citizen or not. If the person answers no then print "You need to be an Indian citizen to vote". If yes, then ask for age. If the age is more than or equal to 18, tell the person that he is allowed to vote. If the user is less than 18, then print the appropriate message.

# citizenship = input("Are you an Irish Citizen(yes/no): ")

# if citizenship == "yes":
#     age = int(input("Enter your age: "))

#     if age >= 18:
#         print("you are allowed to vote.")

#     else:
#         print("You are underaged, you cannot vote")

# elif citizenship == "no":
#     print("You cannot vote")

# else:
#     print("invalid input")

# lesson 2 - take two even numbers from the user and print all the even numbers starting from the first entered even number till the second entered even number

# num1 = int(input("Enter the starting number: "))
# num2 = int(input("Enter the ending number: "))

# for i in range(num1,num2+1):
#     if i %2 == 0:
#         print(i)

# Lesson 3 - take a natural number from the user and print the number of digits the number is having. use while loop

# num = int(input("Enter a natural number: "))
# digit_count = 0

# while num != 0 :
#     num = num //10
#     digit_count = digit_count +1

# print(digit_count)


# lesson 4 - continue to ask a number from user until the user enters a prime number

# while True:
#     num = int(input("Enter a number: "))

#     for j in range(2,num):
#         if num % j==0:
#           break

#     else:
#         print("prime number found")
#         break


# lesson 5 - print mirrored right angled triangle of stars
# rows = int(input("Enter the amount of rows: "))
# for r in range(1,rows+1):
#     for c in range(rows-r):
#         print(end = " ")
#     for j in range (r):
#         print("*", end="")
    
#     print()       
    
            
# # lesson 6 -make the turtle draw a triangle
# import turtle
# screen = turtle.Screen()
# screen.setup(width=600, height=600)

# t = turtle.Turtle() 

# for i in range(3):
#     t.forward(100)
#     t.left(120)

# turtle.done()




