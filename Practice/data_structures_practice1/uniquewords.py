uniquewords = set()
sentence = input("Hello enter a sentence")

uniquewords = set(sentence.split())

occur = {word : (sentence.split()).count(word) for word in uniquewords }

print(occur)
