
products = {
    "Samsung Galaxy": [5, 2, 4, 1, 3],
    "iPhone": [5, 2, 4, 3, 1],
    "Redmi": [4, 5, 2, 3, 1]
}

results = {}

print("SMART PRODUCT REVIEW ANALYZER")
print("PRODUCT COMPARISON")
print("============================")

for product, ratings in products.items():

    total_reviews = len(ratings)
    average_rating = sum(ratings) / total_reviews

    positive = sum(1 for rating in ratings if rating >= 4)
    negative = sum(1 for rating in ratings if rating <= 2)
    neutral = sum(1 for rating in ratings if rating == 3)

    satisfaction = (positive / total_reviews) * 100

    results[product] = {
        "average": average_rating,
        "positive": positive,
        "negative": negative,
        "neutral": neutral,
        "satisfaction": satisfaction
    }

    print("\nProduct:", product)
    print("Total Reviews:", total_reviews)
    print("Average Rating:", round(average_rating, 2))
    print("Positive Reviews:", positive)
    print("Negative Reviews:", negative)
    print("Neutral Reviews:", neutral)
    print("Customer Satisfaction:", round(satisfaction, 2), "%")

# Find the best product based on satisfaction
best_product = max(
    results,
    key=lambda product: results[product]["satisfaction"]
)

print("\n============================")
print("PRODUCT COMPARISON RESULT")
print("============================")
print("Best Product:", best_product)
print(
    "Customer Satisfaction:",
    round(results[best_product]["satisfaction"], 2),
    "%"
)
