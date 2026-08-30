name = ["john" , "hannah", "simon", "fran"]
age = ["10" , "22" , "12" , "16"]

# name_and_age = dict(zip(name,age))
name_and_age = {n: a for n, a in zip(name, age)} # only if the drill asks for a dict comprehension


for name,age in name_and_age.items():
    print(f'{name} : {age}')

