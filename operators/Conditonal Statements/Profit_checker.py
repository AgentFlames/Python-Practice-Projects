actual_price = float(input("Enter the amount you bought it for: "))
selling_price = float(input("Enter for How much you sold it for: "))

if(actual_price < selling_price ):
    profit = selling_price - actual_price
    print("Total profit is = {0}".format(profit))