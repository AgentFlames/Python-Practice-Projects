word = input("Enter a word: ").lower()
UniqueChar = set((word))

print(sorted(UniqueChar))

lettercount = {letter : word.count(letter) for letter in UniqueChar}
print(lettercount)

for letters,count in lettercount.items():
    print(f'"{letters}" : {count}')