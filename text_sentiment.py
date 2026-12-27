
from textblob import TextBlob

reviews = [
    "This phone is amazing",
    "Battery is very poor",
    "The product is okay",
    "Camera quality is excellent",
    "This is the worst product",
    "The phone works normally",
    "I love this product"
]

print("TEXT-BASED SENTIMENT ANALYSIS")
print("=============================")

for review in reviews:

    analysis = TextBlob(review)

    polarity = analysis.sentiment.polarity
    subjectivity = analysis.sentiment.subjectivity

    if polarity > 0:
        sentiment = "Positive"

    elif polarity < 0:
        sentiment = "Negative"

    else:
        sentiment = "Neutral"

    print("\nReview:", review)
    print("Polarity:", round(polarity, 2))
    print("Subjectivity:", round(subjectivity, 2))
    print("Sentiment:", sentiment)
