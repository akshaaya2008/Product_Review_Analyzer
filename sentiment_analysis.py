from textblob import TextBlob

reviews = [
    "This phone is amazing",
    "The battery is very poor",
    "The product is average",
    "Excellent camera quality",
    "Worst product ever",
    "The phone is good"
]

print("SMART PRODUCT REVIEW ANALYZER")
print("=============================")

for review in reviews:

    analysis = TextBlob(review)

    polarity = analysis.sentiment.polarity

    if polarity > 0:
        sentiment = "Positive"

    elif polarity < 0:
        sentiment = "Negative"

    else:
        sentiment = "Neutral"

    print("\nReview:", review)
    print("Polarity:", polarity)
    print("Sentiment:", sentiment)