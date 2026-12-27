import pandas as pd

data = pd.read_csv("reviews.csv")
#first 5 reviews
print("FIRST 5 REVIEWS")
print(data.head())
#display column names and and data types
print("\nDATASET INFORMATION")
print(data.info())
#total number of reviews or rows
print("\nTOTAL REVIEWS")
print(len(data))
#display product names
print("\nPRODUCT NAMES")
print(data["product"].unique())
