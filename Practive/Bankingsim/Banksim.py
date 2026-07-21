

users = []


def pincreator(firstname):
    while True:
        try:
            pin = int(input(f"Hello {firstname} enter your desired PIN (4 digits): "))

            if len(str(pin)) > 4:
                print("too long try again")

            elif len(str(pin)) < 4 :
                print("Too short try again")

            else:
                break

        except ValueError:
            print("Error: invalid input")
        
    return pin



def bankingtasks(fname, sname ,epin):
    while True:
        dec= input("What would you like to do? (balance/deposit/withdraw/logout): ").lower()
        for account in users:
            if f"{fname.lower()}.{sname.lower()}" == account[0] and epin == account[-2]:
                if dec == "balance":
                    if account[-1] == 0:
                        print("There is no Money In your account ")

                    if account[-1] > 0 :
                        print(account[-1])

                elif dec == "deposit":
                    deposition = int(input("Enter the amount that you would like to deposit: "))
                    if deposition > 10000:
                        print("the maximum deposit limit is 10000: ")

                    elif deposition <= 0 :
                        print("Error: Invalid Deposit amount")

                    else: 
                        account[-1] = account[-1] + deposition
                        print(f"{deposition} was added to your account balance")
                        print(f"your account balance is now {account[-1]}")

                elif dec == "withdraw":
                    withdrawal = int(input("Enter the amount that you would like to withdraw: "))

                    if withdrawal == 0 :
                        print("Nothing was withdrawn from your account")

                    elif withdrawal < 0 :
                        print("Error:Invalid Withdrawal amount")
                    
                    elif account[-1] < withdrawal:
                        print("Withdrawal amount exeeds account balance")

                    else:
                        account[-1] = account[-1] - withdrawal
                        print(f"{withdrawal} was withdrawn from the account")
                        print(f"Account balance is now {account[-1]}")

                elif dec == "logout" :
                    exit()







    

    





print("Welcome to the Online Banking System")
while True:
    try: 
        accconfirm = input("Do you have an account(yes/no)?: ")
        
        if accconfirm.lower() == "no":
            acccreationconfirm = input("would you like to create an account(yes/no)?: ")

            if acccreationconfirm.lower() == "yes":
                firstname = input("enter your first name: ")
                surname = input("enter your surname name: ")

                temppin = pincreator(firstname)

                users.append([f"{firstname.lower()}.{surname.lower()}", temppin, 0])

            elif acccreationconfirm.lower() == "no":
                break

            else:
                print("enter a valid answer")

        elif accconfirm.lower() == "yes":
            while True:
                try:
                    entered_firstname = input("enter your first name: ")
                    entered_secondname = input("enter your second name: ")
                    entered_pin = int(input(f"Enter your PIN for the account under {entered_firstname} {entered_secondname}: "))

                    break
                except ValueError:
                    print("Error: Invalid Input, Try Again")

            for (username,pin,balance) in users:
                if (f"{entered_firstname.lower()}.{entered_secondname.lower()}") == username and entered_pin == pin:
                    print("Welcome to your account")
                    bankingtasks(entered_firstname,entered_secondname,entered_pin)

                    break 

            else:
                print("account not found")

        else:
            print("Enter yes or no.")
                
            
    except ValueError:
        print("Error: Invalid Input , Try Again ")
        
    