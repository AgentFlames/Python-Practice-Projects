# balance = 10000
# # --------------------- Setting pin -----------------------
# while True:
#     try:
#         pin = int(input("Enter your desired PIN (4 digits): "))

#         if len(str(pin)) > 4:
#             print("too long try again")

#         elif len(str(pin)) < 4 :
#             print("Too short try again")

#         else:
#             break

#     except ValueError:
#         print("Error: invalid input")

# print()
# print("Welcome to the ATM")
# print()

# # --------------------- checking pin -----------------------
# while True:
#     try: 
#         trys = 5
#         while trys > 0 :
        
#             attempt = int(input("Enter your pin: "))
#             if attempt == pin:
#                 print()
#                 print("correct pin, you may proceed")
#                 trys = 5
#                 break
                

#             else:
#                 trys = (trys -1)
#                 if trys == 0 :
#                     print("ERROR: to much incorrect attempts, try again another time ")
#                     exit()
#                 print(f"you have {trys} trys left")

#             if trys == 0 :
#                 print("ERROR: to much incorrect attempts, try again another time ")
#                 break
#         else:
#             continue

#         break
            
#     except ValueError:
#         print("Error: Enter a valid integer")


# # ------------------------------------------  Function -------------------------------------------- 

# while True:
#     while True:
#         print()
#         try:
#             print("What Would you Like To Do ")
#             func = int(input("1.Withdraw 2.Deposit 3.Check Balance 4.Exit: "))
#             break
        
#         except ValueError:
#             print("Enter a valid Integer")
            

#     match func:
#         # ----------------- withdrawing ------------------------
#         case 1:
#             while True:
#                 try:
#                     withdrawalamount = int(input("Enter the amount you would like to Withdraw: "))
#                     if withdrawalamount > balance:
#                         print(f"Insufficient funds, your balance is €{balance}")
#                         break

#                     balance = balance - withdrawalamount
#                     print(f"Withdrawal successful, your acount balance is now €{balance}")    
#                     break

#                 except ValueError:
#                     print("Error: Enter a valid integer")


#         # ----------------- depositing ------------------------
#         case 2:
#             while True:
#                 try:
#                     depositamount = int(input("How much would you like to deposit: "))
#                     if depositamount <= 0:
#                         print("Error: Enter a valid amount")

#                     elif depositamount > 10000:
#                         print("Error: deposit limit is €10,000 per transaction")

#                     else:
#                         balance = balance + depositamount
#                         print(f"Deposit Successful, Your account balance is €{balance}")
#                         break
                        

#                 except ValueError:
#                     print("Error: Enter a valid integer")

#         case 3:
#             print(f"Your account balance is €{balance}")

#         case 4:
#             exit("Goodbye!")

#         case _:
#             print("Error: Invalid Input, Try again")



