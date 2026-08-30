class bankacc: 
    def __init__(self,user,pin,balance):
        self.user = user
        self.pin = pin
        self.__balance = balance

    def deposit(self):
        while True:
            try:
                amount = int(input("Enter how much you would like to deposit: "))

                if amount <= 0 : 
                    print("ERROR: deposition amount must be more than 0 ")

                else: 
                    self.__balance += amount
                    break
                    
            except ValueError:
                print("ERROR: Invalid Input")

    def withdraw(self):
        while True:
            try:
                amount = int(input("Enter how much you would like to withdraw: "))

                if amount > self.__balance : 
                    print("ERROR: Withdrawing more than account")

                else: 
                    self.__balance -= amount
                    break
                    
            except ValueError:
                print("ERROR: Invalid Input")


    def get_balance(self):
        print(f"Account balance is {self.__balance}")

    def __str__(self):
        return f"\n{'-'*20}Account Info{'-'*20}\nUser: {self.user} \nPin:{self.pin} \nbalance:{self.__balance}\n"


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



while True: 
    try: 
        fname = input("Enter your first name: ")
        sname = input("Enter your second name: ")
        username = f"{fname}.{sname}"
        pin = pincreator(fname)
        balance = int(input("Enter your balance: "))
        break


    except ValueError:
        print("ERROR: Invalid Input")

obj1 = bankacc(username,pin,balance)

while True: 
    try: 
        print("1.Deposit \n2.Withdraw \n3.Balance \n4.View Account details \n5.Exit")
        option = int(input("What function would u like to do : "))

        if option == 1: 
            obj1.deposit()

        elif option == 2:
            obj1.withdraw()

        elif option == 3:
            obj1.get_balance()

        elif option == 4:
            print(obj1)

        elif option == 5:
            exit()

        else:
            print("Invalid Input ")

        

    except ValueError:
        print("ERROR: Invalid Input")