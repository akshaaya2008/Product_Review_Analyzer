reviews = [
    "the camera is very good",
    "this product is bad",
    "the battery is not good",
    "this phone is amazing"
]

stopwords = ["the", "is", "this"]

print("STOPWORD REMOVAL")
print("================")

for review in reviews:

    words = review.split()

    cleaned_words = []

    for word in words:

        if word not in stopwords:
            cleaned_words.append(word)

    cleaned_review = " ".join(cleaned_words)

    print("Original:", review)
    print("Cleaned:", cleaned_review)
    print()