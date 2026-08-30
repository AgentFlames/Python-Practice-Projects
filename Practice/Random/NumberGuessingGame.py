# import random
# lives = 7 
# num = random.randint(1,100)
# won = False

# while lives > 0:
#     while True:
#         try: 
#             guess = int(input("Enter A Number: "))
#             if guess == num:
#                 print("You guessed the number,Congrats!")
#                 lives = 0
#                 won = True
#                 break

#             else: 
#                 lives = lives-1

#                 if num > guess: 
#                     print("Incorrect Guess, You have", lives,"lives remaining,The number is Higher")

#                 else:
#                     print("Incorrect Guess, You have", lives,"lives remaining,The number is Lower")
                    
                

#             break
            
#         except ValueError:
#             print("Error: Enter A Valid Interger")
# if  won == False:
#     print("Out of lives the number was:",num)