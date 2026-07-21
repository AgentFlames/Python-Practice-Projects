import json
print("Welcome to Groccery List ")

shoppinglist = {}
#---------------- saving data ------------------
def save_data():


    with open("Groccery/shopping.json" , "w") as file:
        json.dump(shoppinglist, file)

#---------------- loading data ------------------
def load_data():
    global shoppinglist
    try: 
        with open("Groccery/shopping.json" , "r") as file:
            shoppinglist = json.load(file)
    except FileNotFoundError:
        shoppinglist = {}


# ------------ adding an item ---------------
def  additem():
    while True:
        item = input("Enter the item that u would like to add: ").strip()

        if item == "":
            print("Error: Invalid Input")
        else:
            break
    

    while True:
        try:
            price = float(input("Enter the price of the item: "))
            
            if price <= 0 :
                print("Error:Invalid Input")
            else:
                break
        except ValueError:
            print("Error: Invalid Input ")

    shoppinglist[f"{item}"] =   price
    

# ------------ getting total value ---------------
def tprice():
    return sum(shoppinglist.values())


# ------------ Removing the Value ---------------
def remove():
    item = input("What item would you like to remove: ")

    if f"{item}" in shoppinglist:
        confirmation = input(f"Are you sure you want to do delete {item} (yes/no): ").lower()

        if confirmation == "yes":
            shoppinglist.pop(item)
            print(f"{item} Has been removed")
        else:
            return 0
        
    else:
        print(f"{item} does not exist in the shopping list ")

    
# ------------ Printing Shopping list ---------------
def fullshoppinglist():
    if len(shoppinglist) == 1 :
        var = "item"

    else:
        var = "items"

    
    print(f" \n Shopping list ({len(shoppinglist)} {var})")
    print("-" * 20 )
    for item,price in shoppinglist.items():
        print(f"{item} : €{price}")

    print("")



while True:
    load_data()
    # ------------ The menu ---------------
    print("1. Add items")
    print("2.Get the sum of the items")
    print("3.Print Items and price")
    print("4.Remove Items")
    print("5.Clear List")
    print("6.Exit ")

# ------------ Calling functions based on user input ---------------
    while True:
        try:
            decision = int(input("What would you like to do: "))
            if decision == 1:
                additem()
                save_data()
                break

            elif decision == 2:
                print(f"The sum of the items is {tprice()}")
                break
            
            elif decision == 3:
                fullshoppinglist()
                break

            elif decision == 4:
                remove()
                save_data()
                break

            elif decision == 5:
                ask_deletion = input("Are you sure you want to clear your shopping list(yes/no)? ").lower()

                if ask_deletion == "yes":
                    shoppinglist.clear()
                    save_data()

                    break

                else:
                    break


            elif decision == 6:
                print(exit)
                exit()

        except ValueError:
            print("Error: Give a Valid Input ")






        



