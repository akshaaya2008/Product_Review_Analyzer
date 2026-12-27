from nltk.stem import PorterStemmer

stemmer = PorterStemmer()

words = [
    "playing",
    "played",
    "plays",
    "studies",
    "liked",
    "running",
    "amazing"
]

print("STEMMING")
print("=========")

for word in words:

    stemmed_word = stemmer.stem(word)

    print(word, "->", stemmed_word)