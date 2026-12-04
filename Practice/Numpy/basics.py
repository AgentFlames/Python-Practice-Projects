import numpy as np

# ------------- creating arrays ------------

# arr = np.array([1,2,3,4,5])

# print(arr)
# print(type(arr))

# a_arr = np.array(42)
# print(a_arr)

# b_arr = np.array([1,2,3,4,5])
# print(b_arr)

# c_arr = np.array([[1,2,3], [4,5,6]])
# print(c_arr)

# d_arr = np.array([[[1,2,3],[4,5,6],[7,8,9]]])
# print(d_arr)

# print(a_arr.ndim)
# print(b_arr.ndim)
# print(c_arr.ndim)
# print(d_arr.ndim)


# arr = np.array([1,2,3,4], ndmin = 5)
# print(arr.ndim)

# ------------- array indexing ------------

# arr1 = np.array([1,2,3,4])
# print(arr1[1] + arr1[3])

# arr2 = np.array([[1,2,3], [4,5,6]])
# print(arr2[0,1])

# arr3 = np.array([[[1,2,3],[4,5,6]], [[7,8,9],[10,11,12]]])
# print(arr3[1,1,0])

# print(arr2[-1,-1])

# ------------- Array Slicing ------------

# arr = np.array([1,2,3,4,5,6,7,8])

# print(arr[1:5])
# print(arr[4:])
# print(arr[:4])
# print(arr[-3:-1])
# print(arr[::2])

# arr = np.array([[1, 2, 3, 4, 5, 6], [ 7, 8, 9, 10, 11, 12]])
# print(arr[1,1:4])

# print(arr[0:2, 2])
# print(arr[0:2,1:4])

# ------------- Data Types ------------

# i - integer
# b - boolean
# u - unsigned integer
# f - float
# c - complex float
# m - timedelta
# M - datetime
# O - object
# S - string
# U - unicode string
# V - fixed chunk of memory for other type ( void )

# arr = np.array([1,2,3,4,5])
# print(arr.dtype)

# arr = np.array(["banana", "apple", "cherry"])
# print(arr.dtype)

# arr = np.array([1,2,3,4,5], dtype='S')
# print(arr)
# print(arr.dtype)

# arr = np.array([1,2,3,4,5], dtype='i4')
# print(arr)
# print(arr.dtype)

# arr = np.array([1.1, 2.1, 3.1])
# newarr = arr.astype('i') # you can also put int as parameter value aswell
# print(newarr)
# print(newarr.dtype)

# arr = np.array([1, 0, 3])
# newarr = arr.astype(bool)
# print(newarr)
# print(newarr.dtype)

# ------------- Copy vs View ------------

# arr = np.array([1,2,3,4,5])
# x = arr.copy()
# y = arr.view()

# arr[0] = 10
# y[3] = 10

# print(arr)
# print(x)
# print()
# print(arr)
# print(y)

# print(x.base)
# print(y.base)

# ------------- Array Shape ------------
# arr = np.array([[1,2,3,4], [5,6,7,8]])
# arr2 = np.array([1,2,3,4], ndmin= 5)

# print(arr.shape)
# print(arr2)
# print(arr2.shape)

# --------------- Array Reshaping --------------
# arr = np.array([1,2,3,4,5,6,7,8,9,10,11,12])
# newarr = arr.reshape(2,3,2)
# print(arr)
# print(newarr)

# This will give an error 
# arr = np.array([1,2,3,4,5,6,7,8])
# newarr = arr.reshape(3,3)

# arr = np.array([1,2,3,4,5,6,7,8])
# print(arr.reshape(2,4).base)

# arr = np.array([1,2,3,4,5,6,7,8])
# newarr = arr.reshape(2,2,-1)
# print(newarr)

# arr = np.array([[1,2,3,4],[5,6,7,8]])
# newarr = arr.reshape(-1)
# print(newarr)

# --------------- Array Iterating --------------
# arr = np.array([1,2,3,4,5])
# for x in arr: 
#     print(x)

# arr = np.array([[1,2,3,4], [5,6,7,8]])
# for x in arr: 
#     print(x, end=" ")

# print()

# for x in arr: 
#     for y in x: 
#         print(y, end= " ")

# arr = np.array([[[1,2,3,4], [5,6,7,8], [9,10,11,12]]])
# for x in arr: 
#     print(x, end=" ")

# print()

# for x in arr: 
#     for y in x:
#         for z in y: 
#             print(z, end = " ")

# arr = np.array([[[1,2,3,4], [5,6,7,8], [9,10,11,12]]])
# for x in np.nditer(arr):
#     print(x, end = " ")

# arr = np.array([1, 2, 3])

# for x in np.nditer(arr, flags=['buffered'], op_dtypes=['S']):
#   print(x)

# arr = np.array([[1,2,3,4], [5,6,7,8]])

# for x in np.nditer(arr[: , ::2]): 
#     print(x)

# arr = np.array([1,2,3])
# for idx, x in np.ndenumerate(arr):
#     print({idx},{x})

# arr = np.array([[1, 2, 3, 4], [5, 6, 7, 8]])

# for idx, x in np.ndenumerate(arr):
#   print(f"{idx} {x}")

# --------------- Filtering Arrays --------------
# arr = np.array([1,2,3,4])
# x = [True, False, True, False]

# newarr = arr[x]
# print(newarr)

# arr = np.array([1,2,3,4])
# filter_arr = []
# for element in arr: 
#     if element > 2: 
#         filter_arr.append(True)

#     else: 
#         filter_arr.append(False)

# newarr = arr[filter_arr]
# print(filter_arr)
# print(newarr)

# arr = np.array([1,2,3,4,5,6,7,8])
# filter_arr = []

# for element in arr: 
#     if element %2 == 0: 
#         filter_arr.append(True)

#     else: 
#         filter_arr.append(False)

# newarr = arr[filter_arr]
# print(filter_arr)
# print(newarr)

# arr = np.array([1,2,3,4])
# filter_arr = arr > 2
# newarr = arr[filter_arr]

# print(filter_arr)
# print(newarr)

# ---------------- Joining NumPy Arrays -------------

# arr1 = np.array([1,2,3,4])
# arr2 = np.array([5,6,7,8])
# arr = np.concatenate((arr1, arr2))
# print(arr)

# arr1 = np.array([[1,2], [3,4]])
# arr2 = np.array([[5,6], [7,8]])
# arr = np.concatenate((arr1, arr2), axis=1)
# print(arr)

# arr1 = np.array([1,2,3,4])
# arr2 = np.array([5,6,7,8])
# arr = np.stack((arr1,arr2), axis=1)
# print(arr)

# arr1 = np.array([1,2,3,4])
# arr2 = np.array([5,6,7,8])
# arrh = np.hstack((arr1, arr2))
# arrv = np.vstack((arr1, arr2))
# arrd = np.dstack((arr1, arr2))
# print(arrh)
# print(arrv)
# print(arrd)

# ---------------- Splitting NumPy Arrays -------------

# arr = np.array([1,2,3,4,5,6])
# newarr = np.array_split(arr,3)
# print(newarr)

# arr = np.array([1,2,3,4,5,6])
# newarr = np.array_split(arr,4)
# print(newarr)

# arr = np.array([1,2,3,4,5,6])
# newarr = np.array_split(arr,3)
# print(newarr[0])
# print(newarr[1])
# print(newarr[2])

# arr = np.array([[1,2,3], [4,5,6], [7,8,9],[10,11,12], [13,14,15], [16,17,18]])
# newarr = np.array_split(arr,3)
# print(newarr)

# newarr = np.array_split(arr,3, axis=1)
# print(newarr)

# hnewarr = np.hsplit(arr,3)
# print(hnewarr)

# ---------------- Searching Arrays -------------
# arr = np.array([1,2,3,2,4,5,2])
# x = np.where(arr == 2)
# print(x)

# arr = np.array([10,11,67,82,51])
# x = np.where(arr %2 == 1)
# print(x)

# arr = np.array([1,2,3,4,5,6,7,8,9,10])
# x = np.where(arr %2 ==0 )
# print(x)

# arr = np.array([1,2,4,5,6])
# y=3
# x = np.searchsorted(arr,y)
# print(x)
# newarr = np.insert(arr,x,y)
# print(arr)
# print(newarr)

# arr = np.array([1,2,3,4])
# x = np.searchsorted(arr, 3, side="right")
# y = np.searchsorted(arr, 3, side="left")
# print(f"Left Side index : {y}")
# print(f"Right Side index : {x}")

# arr = np.array([1,3,5,7])
# y = [2,4,6]
# x = np.searchsorted(arr, y)
# newarr = np.insert(arr, x, y)
# print(x)
# print(arr)
# print(newarr)

# ---------------- Sorting Arrays -------------

# arr = np.array([3,0,1,4,2])
# print(np.sort(arr))

# arr = np.array(["banana","eggfruit" ,"cherry","dates", "apple",])
# print(np.sort(arr))

# arr = np.array([False, True,True,False, True,False])
# print(np.sort(arr))

# arr = np.array([[5,2,4], [3,6,1]])
# print(np.sort(arr))

