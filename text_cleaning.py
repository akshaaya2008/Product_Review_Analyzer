import string
def clean_review(review):
    # Convert to lowercase
    review = review.lower()
    # Remove punctuation
    review = review.translate(str.maketrans("", "", string.punctuation))
    # Remove extra spaces
    review = " ".join(review.split())
    return review
reviews = [
    "THIS PHONE IS AMAZING!!!",
    "Very Poor Battery...",
    "Great PHONE!!! 😊",
    "   GOOD PRODUCT   ",
    "sooo Good"
]
print("ORIGINAL REVIEWS")
print("================")
for review in reviews:
    print(review)
print("\nCLEANED REVIEWS")
print("================")
for review in reviews:
    cleaned = clean_review(review)
    print(cleaned)