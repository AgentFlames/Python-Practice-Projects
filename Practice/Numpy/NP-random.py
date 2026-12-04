from numpy import random
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
# -------------- Random Intro ---------------
# x = random.randint(100)
# print(x)

# x = random.rand()
# print(x)

# x = random.randint(100,size=5)
# print(x)

# x = random.randint(100,size=(3,5))
# print(x)

# x = random.rand(5)
# print(x)

# x = random.rand(2,6)
# print(x)

# x = random.choice([5,2,90,12])
# print(x)

# x = random.choice([2,5,8,10,23], size = (3,4))
# print(x)

# --------------- Random Distribution -------------
# x = random.choice([6,32,13,12], p=[0.6, 0.1,00, 0.3] , size=100)
# print(x)

# x = random.choice([6,32,13,12], p=[0.6, 0.1,00, 0.3] , size=(4,3))
# print(x)

# ------------------- Random Permutations of Elements -----------------
# arr = np.array([5,4,3,2,1])
# print(random.permutation(arr)) # only changes what is printed

# random.shuffle(arr) # changes the actual array
# print(arr)

# ----------------- Seaborn --------------- 

# sns.displot([0,1,2,3,4,5], discrete = True)
# plt.show()

# sns.displot([0,1,2,3,4,5], kind = "kde")
# plt.show()

#  ------------ normal(gausian) distribution ------------
# loc - (Mean) where the peak of the bell exists.
# scale - (Standard Deviation) how flat the graph distribution should be.
# size - The shape of the returned array.

# x = random.normal(loc = 1, scale=2, size=(2,3))
# print(x)

# sns.displot(random.normal(size=1000), kind='kde')
# plt.show()

# ----------- Binomial Distribution -------------

# n - number of trials.
# p - probability of occurrence of each trial (e.g. for toss of a coin 0.5 each).
# size - The shape of the returned array.

# x = random.binomial(n=100, p=0.5, size=10)
# print(x)

# sns.displot(random.binomial(n=10, p=0.5, size=10000))
# plt.show()

# ------------- Poisson Distribution ---------------
# lam - rate or known number of occurrences e.g. 2 for above problem.
# size - The shape of the returned array.

# x = random.poisson(lam=10, size=10)
# print(x)

# sns.displot(random.poisson(lam=2, size=1000))
# plt.show()

# data = { 
#     "normal" : random.normal(loc=50, scale=7, size=1000),
#     "poisson" : random.poisson(lam=50, size=1000)
#     }
# sns.displot(data, kind='kde')
# plt.show()

# data = { 
#     "binomial" : random.binomial(n=1000, p=0.01, size=1000),
#     "poisson" : random.poisson(lam=10, size=1000)
# }

# sns.displot(data, kind='kde')
# plt.show()

# --------------- Uniform Distrubution -------------- 
# x = random.uniform(size=(2,3))
# print(x)

# sns.displot(random.uniform(size=1000), kind="kde")
# plt.show()

# --------------- Logistic Distribution ----------------

# x = random.logistic(loc=1, scale=2, size=(2,3))
# print(x)

# sns.displot(random.logistic(size=1000), kind='kde')
# plt.show()

# data = { 
#     "normal" : random.normal(scale=2, size=1000),
#     "logistic" : random.logistic(size=1000)
# }

# sns.displot(data, kind='kde')
# plt.show()

#  ------------- multinomial distribution ----------- 
# x = random.multinomial(n=100, pvals=[1/6, 1/6,1/6, 1/6, 1/6, 1/6, 1/6])
# print(x)

#  --------------- Exponential Distribution -------------
# x = random.exponential(scale=2, size=(2,3))
# print(x)

# sns.displot(random.exponential(size=1000), kind='kde')
# plt.show()

# ----------- Chi Square distribution ------------
# x = random.chisquare(df=2, size=(2,3))
# print(x)

# sns.displot(random.chisquare(df=1, size=1000), kind='kde')
# plt.show()

# ---------- pareto distribution ------------- 
# x = random.pareto(a=2, size=(2,3))
# print(x)

# sns.displot(random.pareto(a=2, size=1000))
# plt.show()

# ------------------ Zipf distribution ---------------- 
# x = random.zipf(a=2, size=(2,3))
# print(x)

# x = random.zipf(a=2, size=1000)
# sns.displot(x[x<10])
# plt.show()