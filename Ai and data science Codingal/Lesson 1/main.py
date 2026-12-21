def sum_formula(n): 
    total = n * (n+1)//2 
    steps = 1 
    return total, steps

def sum_loop(n): 
    total = 0
    steps = 0 
    for student in range(1,n+1): 
        total+= student
        steps +=1

    return total,steps

def sum_double_loop(n): 
    total = 0 
    steps = 0 

    for student in range(1,n+1): 
        for point in range(1,student + 1): 
            total += point
            steps+=1

    return total, steps

n= int(input("How many students in the contest? : "))
print(f"contest with n = {n} (student k earns k points)")

print()

total,steps = sum_formula(n)
print(f"Formula         : total = {total}   steps = {steps}")

total,steps = sum_loop(n)
print(f"Loop            : total = {total}   steps = {steps}")

total,steps = sum_double_loop(n)
print(f"Double Loop     : total = {total}   steps = {steps}")
