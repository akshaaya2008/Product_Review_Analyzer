import nltk
from nltk.stem import WordNetLemmatizer

lemmatizer = WordNetLemmatizer()

words = [
    "cars",
    "studies",
    "running",
    "playing",
    "better"
]

print("LEMMATIZATION")
print("=============")

for word in words:

    result = lemmatizer.lemmatize(word)

    print(word, "->", result)