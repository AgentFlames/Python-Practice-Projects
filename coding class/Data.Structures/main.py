# ----------------------------------------lesson 1 -  getting started with lists----------------------------------------
# activity 1 - demonstrations of lists
# li = [1,2,3,4]
# print(li)
# print(type(li))

# print()

# li = []
# print(li)

# print()

# primes = [2,3,5,7]
# print(primes[4])

# activity 2 - store a list of marks in a variable. then print the sum and average of the marks

# marks = [100,95,43,76,59]
# sum = 0

# for m in marks:
#     sum = sum + m


# print("sum =", sum)
# avg = sum / 5 
# print("average =", avg)

# activity 3 -  store a list of marks in a variable. then print the higest and lowest marks
# marks = [100,95,43,76,59]

# marks.sort()

# print("Lowest marks =", marks[0])

# print("Highest marks =", marks[-1])

# activity 4 - store a list of fruit names in a variable. then print those fruit names from the list, that starts with letter a

# fruits = ["banana", "apple", "apricot", "kiwi", "mango"]

# for f in fruits:
#     if f[0] == "a":
#         print(f)


# -------------------------------------------------lesson 2 tuples-------------------------------------------------
# activity 1 - demonstration of tuples
# tu = (1,2,3,4)
# print(tu)
# print(type(tu))

# print()

# tu = []
# print(tu)

# print()

# primes = (2,3,5,7)
# print(primes[2])

# activity 2 - store a Tuples of marks in a variable. then print the sum and average of the marks
# marks = (100,95,43,76,59)
# sum = 0

# for m in marks:
#     sum = sum + m


# print("sum =", sum)
# avg = sum / 5 
# print("average =", avg)

# activity 3 -  store a Tuple of marks in a variable. then print the higest and lowest marks
# marks = (100,95,43,76,59)



# print("Lowest marks =", min(marks))

# print("Highest marks =", max(marks))


# activity 4 - check if it is possible to overwrite an element in list and tuple

# fruits = ["banana", "apple", "apricot", "kiwi", "mango"]

# fruits[0] = "guava"
# print(fruits)

# vegetables = ("Spinach", "Carrot", "Tomato" )

# vegetables[0] = "Cucumber" # this is not allowed since tuples are immutable
# print(vegetables)

# activity 5 - check if its possible to add/delete an element to list and tuple

# fruits = ["banana", "apple", "apricot", "kiwi", "mango"]
# # yes its possible 
# fruits.append("orange")
# print(fruits)


# vegetables = ("Spinach", "Carrot", "Tomato" )
# # no not possible becuase tuple in ummutable

# ----------------------------------------------Lesson 3 - dictionary ------------------------------------------
# activity 1 - demonstration of a dictionary 

# mydetails = {"name":"john", "age":23, "nationality": "irish"}
# print(mydetails)
# print(type(mydetails))

# mydetails["age"] = 35
# print(mydetails)

# activty 2 - create a list of 3 students. each student is having 4 details - id, name, age and country. store each student detail as a dictionary

# student1 = {"id":14534, "name": "steve", "age": 21 , "country": "india"}
# student2 = {"id":56356, "name": "milan", "age": 23 , "country": "latvia"}
# student3 = {"id":98343, "name": "joe", "age": 19 , "country": "brazil"}
