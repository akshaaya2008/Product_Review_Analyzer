
reviews = [
    "The camera is excellent",
    "Battery drains very quickly",
    "Good value for money",
    "Very smooth performance",
    "Poor build quality",
    "Fast delivery and good service",
    "The camera is amazing but battery is poor"
]

aspects = {
    "Battery": ["battery"],
    "Camera": ["camera"],
    "Price": ["price", "expensive", "money", "value"],
    "Performance": ["performance", "smooth", "slow"],
    "Quality": ["quality", "build"],
    "Delivery": ["delivery", "service"]
}

positive_words = [
    "excellent", "amazing", "good", "smooth", "fast"
]

negative_words = [
    "poor", "bad", "slow", "drains", "expensive"
]

print("IMPROVED ASPECT-BASED SENTIMENT ANALYSIS")
print("========================================")

for original_review in reviews:
    print("\nReview:", original_review)

    # Divide review around contrast words
    parts = original_review.lower().replace(" but ", "|").split("|")

    for aspect, keywords in aspects.items():
        for part in parts:
            if any(word in part for word in keywords):

                if any(word in part for word in positive_words):
                    sentiment = "Positive"

                elif any(word in part for word in negative_words):
                    sentiment = "Negative"

                else:
                    sentiment = "Neutral"

                print(aspect, ":", sentiment)
                break
