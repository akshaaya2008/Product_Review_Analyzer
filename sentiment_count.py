from textblob import TextBlob

reviews = [
    "This phone is amazing",
    "The battery is very poor",
    "The product is average",
    "Excellent camera quality",
    "Worst product ever",
    "The phone is good",
    "Very bad performance",
    "I love this product",
    "Not satisfied with the quality",
    "The product is okay"
]

# Initialize counters
positive = 0
negative = 0
neutral = 0

# Analyze each review
for review in reviews:

    analysis = TextBlob(review)
    polarity = analysis.sentiment.polarity

    if polarity > 0:
        positive += 1

    elif polarity < 0:
        negative += 1

    else:
        neutral += 1

# Calculate total reviews
total = len(reviews)

# Calculate percentages
positive_percentage = (positive / total) * 100
negative_percentage = (negative / total) * 100
neutral_percentage = (neutral / total) * 100

# Display results
print("SMART PRODUCT REVIEW ANALYZER")
print("=============================")

print("Total Reviews:", total)

print("\nSENTIMENT RESULTS")
print("=================")

print("Positive Reviews:", positive)
print("Negative Reviews:", negative)
print("Neutral Reviews:", neutral)

print("\nSENTIMENT PERCENTAGES")
print("=====================")

print("Positive:", round(positive_percentage, 2), "%")
print("Negative:", round(negative_percentage, 2), "%")
print("Neutral:", round(neutral_percentage, 2), "%")

print("\nCustomer Satisfaction:",
      round(positive_percentage, 2), "%")
