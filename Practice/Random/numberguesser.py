import random 

randnum = random.randint(1,20) 
totalguesses = 0
print("Guess the number between 1-20")
while True: 
    try: 
        totalguesses +=1
        guessnum = int(input("Guess the number: "))

        if guessnum == randnum: 
            break

        elif 0>=guessnum or guessnum>20 : 
            print("The number is in the incorrect range")

        else: 
            if guessnum > randnum:
                print("Incorrect guess try lower")
            else: 
                print("Incorrect guess try higher")

            

    except ValueError: 
        print("ERROR: Incorrect Input")


print(f"you guessed the correct number well done, it took you {totalguesses} guesses")
