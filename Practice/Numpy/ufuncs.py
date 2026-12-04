import numpy as np
from math import log

# ------------------- Intro -------------------
# x = [1,2,3,4]
# y = [7,6,5,4]
# z = np.add(x,y)

# ------------- unfunc Create Function ------------

# def myadd(x,y): 
#     return x+y

# myadd = np.frompyfunc(myadd, 2,1)

# print(myadd([1,2,3,4], [5,6,7,8]))

# print(type(np.concatenate))

# ----------- Simple Arithmetic -------------
# arr1 = np.array([1,2,3,4,5,6])
# arr2 = np.array([11, 12,13,14,15,16])
# newarr = np.add(arr1,arr2)
# print(newarr)

# arr1 = np.array([100, 200, 300, 400, 500, 600])
# arr2 = np.array([200, 123, 295, 343, 485, 125])
# newarr = np.subtract(arr1, arr2)
# print(newarr)

# arr1 = np.array([1,2,3,4,5,6])
# arr2 = np.array([1,2,3,4,5,6])
# newarr = np.multiply(arr1, arr2)
# print(newarr)

# arr1 = np.array([10,20,30,40,50,60])
# arr2 = np.array([5, 23, 1, 6, 18, 4])
# newarr = np.divide(arr1,arr2)
# print(newarr)

# arr1 = np.array([10,20,30,40,50,60])
# arr2 = np.array([1,2,3,4,5,6])
# newarr = np.power(arr1, arr2)
# print(newarr)

# arr1 = np.array([10,20,30,40,50,60])
# arr2 = np.array([7, 3, 9, 11, 13, 21])
# newarr = np.mod(arr1, arr2) # or np.remainder()
# print(newarr)

# arr = np.array([-1, -2, 1, -3,-4,5])
# newarr = np.absolute(arr)  # or np.abs()
# print(newarr)

# -------------- Rounding Decimals --------------
# arr = np.round(5.17834, 2)
# print(arr)

# arr = np.floor([-5.828474, 7.122433])
# print(arr)

# arr = np.ceil([-5.828474, 7.122433])
# print(arr)

# ------------------ Logs --------------

# arr = np.arange(1,10)
# print(np.log2(arr))

# arr = np.arange(1,10)
# print(np.log10(arr))

# arr = np.arange(1,10)
# print(np.log(arr))

# nplog = np.frompyfunc(log, 2, 1)
# print(nplog(100,15))

# ------------------ summation ------------------
# arr1 = np.array([1,2,3,4])
# arr2 = np.array([4,3,2,1])

# newarr1 = np.sum([arr1, arr2])
# newarr2 = np.sum([arr1,arr2], axis=1)
# newarr3 = np.cumsum([arr1])

# print(newarr1)
# print(newarr2)
# print(newarr3)

# ------------------- products ---------------------
# arr1 = np.array([1,2,3,4])
# arr2 = np.array([5,6,7,8])

# newarr1 = np.prod(arr1)
# newarr2 = np.prod([arr1,arr2])
# newarr3 = np.prod([arr1,arr2],axis=1)
# newarr4 = np.prod([arr1,arr2],axis=0)
# newarr5 = np.cumprod(arr1)

# print(newarr1)
# print(newarr2)
# print(newarr3)
# print(newarr4)
# print(newarr5)

# ------------------ Differences ------------------
# arr = np.array([9,27,45,18])
# newarr = np.diff(arr)
# newarr1 = np.diff(arr, n=2)
# print(newarr)
# print(newarr1)

# ----------------- Finding LCM --------------------
# num1 = 3
# num2 = 1000
# x = np.lcm(num1, num2)
# print(x)

# arr = np.array([4,8,12])
# x = np.lcm.reduce(arr)
# print(x)

# arr = np.arange(1,11)
# x = np.lcm.reduce(arr)
# print(x)

# ------------- Finding GCD --------------
# num1 = 8
# num2 = 12
# x = np.gcd(num1, num2)
# print(x)

# arr = np.array([35, 90, 80, 25])
# x = np.gcd.reduce(arr)
# print(x)

# ---------- Trig Functions --------------
# x = np.sin(np.pi/2)
# print(x)

# arr = np.array([np.pi/2,np.pi/3,np.pi/4,np.pi/5,np.pi/6])
# xx = np.sin(arr)
# print(xx)

# arr = np.array([90,180,270,360])
# x = np.deg2rad(arr)
# print(x)

# arr = np.array([np.pi/2, np.pi, 1.5*np.pi, 2*np.pi])
# x = np.rad2deg(arr)
# print(x)

# x = np.arcsin(1.0)
# print(x)

# arr = np.array([1,-1,0.1])
# x = np.arcsin(arr)
# print(x)

# base = 3 
# prep = 4

# x = np.hypot(base, prep)
# print(x)

# --------------- Hyperbolic Functions --------------

# x = np.sinh(np.pi/2)
# arr = np.array([np.pi/2,np.pi/3,np.pi/4,np.pi/5,np.pi/6])
# y = np.cosh(arr)
# print(y)
# print(x)

# x = np.arcsinh(1.0)
# print(x)

# arr = np.array([0.1, 0.2, 0.5])
# x = np.arctanh(arr)
# print(x)

# ---------------- Set Operations ---------------
# arr = np.array([1,1,1,1,1,2,2,2,4,5,6,7])
# x = np.unique(arr)
# print(x)

# arr1 = np.array([5,1,3,4,2])
# arr2 = np.array([9,8,5,2,6])

# newarr1 = np.union1d(arr1, arr2)
# newarr2 = np.intersect1d(arr1,arr2, assume_unique=True)
# newarr3 = np.setdiff1d(arr1, arr2 ,assume_unique=True)
# newarr4 = np.setxor1d(arr1, arr2, assume_unique=True)

# print(newarr1)
# print(newarr2)
# print(newarr3)
# print(newarr4)


