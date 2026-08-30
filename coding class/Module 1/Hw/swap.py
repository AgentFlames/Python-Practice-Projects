# Q. store three numbers in three variables (a, b, c) respectively. then swap a, b and c. meaning a should have the value of b, b should have the value of c and c should have the value of a. finally print the values of a, b and c. hint: you can use a temporary variable to help with the swapping

a = 10
b = 5
c = 15

temp = c
c = b
b = a 
a = temp

print( a)
print(b)
print(c)