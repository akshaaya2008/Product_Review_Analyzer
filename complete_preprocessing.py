import string
from nltk.stem import WordNetLemmatizer

# Create lemmatizer
lemmatizer = WordNetLemmatizer()

# Stopwords (preserving important negation words)
stopwords = [
    "the", "is", "a", "an", "and",
    "this", "was", "are", "for", "of"
]

# Text preprocessing function
def clean_review(review):

    # Step 1: Lowercase
    review = review.lower()

    # Step 2: Remove punctuation
    review = review.translate(
        str.maketrans("", "", string.punctuation)
    )

    # Step 3: Remove extra spaces
    review = " ".join(review.split())

    # Step 4: Tokenization
    words = review.split()

    # Step 5: Stopword removal
    filtered_words = []

    for word in words:
        if word not in stopwords:
            filtered_words.append(word)

    # Step 6: Lemmatization
    final_words = []

    for word in filtered_words:
        final_words.append(
            lemmatizer.lemmatize(word, pos="v")
        )

    return " ".join(final_words)


# Customer reviews
reviews = [
    "THIS PHONE IS AMAZING!!!",
    "Very Poor Battery...",
    "The cameras are working well",
    "This product is not good",
    "The phones are playing music"
]

print("SMART PRODUCT REVIEW ANALYZER")
print("=============================")

for review in reviews:

    cleaned = clean_review(review)

    print("\nOriginal:", review)
    print("Processed:", cleaned)