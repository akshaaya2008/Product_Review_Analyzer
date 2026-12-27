
import matplotlib.pyplot as plt

products = ["Samsung Galaxy", "iPhone", "Redmi"]

ratings = [3.0, 3.0, 3.0]
positive_reviews = [2, 2, 2]
negative_reviews = [2, 2, 2]
satisfaction = [40, 40, 40]

# Chart 1: Average product ratings
plt.figure(figsize=(8, 5))
plt.bar(products, ratings)
plt.title("Average Product Rating Comparison")
plt.xlabel("Products")
plt.ylabel("Average Rating")
plt.ylim(0, 5)
plt.show()

# Chart 2: Positive and negative reviews
plt.figure(figsize=(8, 5))

plt.bar(products, positive_reviews, label="Positive Reviews")
plt.bar(
    products,
    negative_reviews,
    bottom=positive_reviews,
    label="Negative Reviews"
)

plt.title("Positive and Negative Reviews")
plt.xlabel("Products")
plt.ylabel("Number of Reviews")
plt.legend()
plt.show()

# Chart 3: Customer satisfaction
plt.figure(figsize=(8, 5))
plt.bar(products, satisfaction)
plt.title("Customer Satisfaction Comparison")
plt.xlabel("Products")
plt.ylabel("Satisfaction Percentage")
plt.ylim(0, 100)
plt.show()

print("All charts generated successfully!")
