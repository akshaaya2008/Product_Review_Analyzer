
import re
import string

# Sample customer reviews
reviews = [
    "THIS PHONE IS AMAZING!!!",
    "Very Poor Battery...",
    "Great PHONE!!!",
    "   GOOD PRODUCT   ",
    "The camera is very good!"
]

# Common English stopwords
stopwords = [
    "the", "is", "a", "an", "and",
    "are", "was", "were", "in", "of",
    "to", "very"
]

print("NLP TEXT PREPROCESSING")
print("======================")

for review in reviews:

    print("\nOriginal Review:", review)

    # Step 1: Lowercase conversion
    text = review.lower()

    # Step 2: Remove punctuation
    text = text.translate(
        str.maketrans("", "", string.punctuation)
    )

    # Step 3: Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    # Step 4: Tokenization
    words = text.split()

    # Step 5: Stopword removal
    cleaned_words = [
        word for word in words
        if word not in stopwords
    ]

    cleaned_text = " ".join(cleaned_words)

    print("Cleaned Review:", cleaned_text)
    print("Tokens:", cleaned_words)

print("\nPreprocessing completed successfully!")
