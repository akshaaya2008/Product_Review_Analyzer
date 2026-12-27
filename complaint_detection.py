
reviews = [
    "Battery drains very quickly",
    "The phone gets heated during use",
    "Camera quality is very poor",
    "The phone is slow and hangs frequently",
    "The product arrived damaged",
    "Delivery was delayed",
    "The phone works perfectly",
    "Charging takes too much time"
]

complaints = {
    "Battery Problem": [
        "battery", "drains", "charging"
    ],
    "Heating Problem": [
        "heating", "heated", "hot", "overheats"
    ],
    "Camera Problem": [
        "camera", "blurry", "unclear"
    ],
    "Performance Problem": [
        "slow", "lag", "hangs"
    ],
    "Quality Problem": [
        "broken", "damaged", "poor"
    ],
    "Delivery Problem": [
        "delayed", "late", "missing"
    ]
}

print("CUSTOMER COMPLAINT DETECTION")
print("============================")

for review in reviews:
    review_lower = review.lower()
    found_complaints = []

    for category, keywords in complaints.items():
        if any(word in review_lower for word in keywords):
            found_complaints.append(category)

    print("\nCustomer Review:", review)

    if found_complaints:
        print("Complaint Detected: Yes")

        for complaint in found_complaints:
            print("Complaint Category:", complaint)
    else:
        print("Complaint Detected: No")
        print("Complaint Category: None")
