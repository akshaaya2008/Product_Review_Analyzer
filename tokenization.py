import string

def clean_review(review):

    review = review.lower()
    review = review.translate(str.maketrans("", "", string.punctuation))
    review = " ".join(review.split())

    return review


review = "THIS CAMERA IS AMAZING!!!"

cleaned_review = clean_review(review)

tokens = cleaned_review.split()

print("Cleaned Review:", cleaned_review)
print("Tokens:", tokens)