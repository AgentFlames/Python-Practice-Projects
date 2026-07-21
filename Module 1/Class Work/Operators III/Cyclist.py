#three cyclists are riding at their respective speeds. Print the cyclists who are riding less than the average speed
cyclist1 = float(input("Enter the speed of cyclist 1(in km/s): "))
cyclist2 = float(input("Enter the speed of cyclist 2(in km/s): "))
cyclist3 = float(input("Enter the speed of cyclist 3(in km/s): "))

average_speed = (cyclist1 + cyclist2 + cyclist3)/3
average_speed = round(average_speed,1)
print(average_speed)

if cyclist1<average_speed:
 print("cyclist 1's speed is lower then the average speed")

if cyclist2<average_speed :
 print("cyclist 2's speed is lower then the average speed")

if cyclist3<average_speed :
 print("cyclist 3's speed is lower then the average speed")

