# ============================================================
# SUPPLY CHAIN DATA CLEANING PROJECT
# Dataset: DataCo Supply Chain
# Purpose: Clean and prepare data for Microsoft Fabric and SQL
# ============================================================


# ------------------------------------------------------------
# 1. IMPORT REQUIRED LIBRARY
# ------------------------------------------------------------

# Pandas is used for loading, cleaning and transforming the dataset
import pandas as pd


# ------------------------------------------------------------
# 2. LOAD THE DATASET
# ------------------------------------------------------------

# Load the cleaned supply chain CSV file into a Pandas DataFrame
# UTF-8 encoding is used to correctly read special characters
df = pd.read_csv(
    "DataCoSupplyChain_Cleaned.csv",
    encoding="utf-8",
    low_memory=False
)

print("Dataset loaded successfully.")

# Display first 5 rows
print(df.head())


# ------------------------------------------------------------
# 3. CHECK DATASET SIZE
# ------------------------------------------------------------

# Check the number of rows and columns in the dataset
print("\nDataset Shape:")
print(df.shape)

print("\nTotal Rows:", df.shape[0])
print("Total Columns:", df.shape[1])


# ------------------------------------------------------------
# 4. CHECK COLUMN NAMES
# ------------------------------------------------------------

# Display all column names to understand the dataset structure
print("\nColumn Names:")
print(df.columns.tolist())


# ------------------------------------------------------------
# 5. STANDARDIZE COLUMN NAMES
# ------------------------------------------------------------

# Convert all column names to lowercase
# Remove unnecessary spaces from the beginning and end
# Replace spaces with underscores for SQL-friendly column names
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

print("\nColumn names standardized successfully.")


# ------------------------------------------------------------
# 6. CHECK DUPLICATE RECORDS
# ------------------------------------------------------------

# Count exact duplicate rows in the dataset
duplicate_count = df.duplicated().sum()

print("\nDuplicate Rows:", duplicate_count)


# Remove exact duplicate rows if any are found
df = df.drop_duplicates()

print("Duplicate rows removed successfully.")


# ------------------------------------------------------------
# 7. CHECK MISSING VALUES
# ------------------------------------------------------------

# Count missing values in each column
missing_values = df.isnull().sum()

# Display only columns containing missing values
print("\nColumns With Missing Values:")
print(missing_values[missing_values > 0])


# ------------------------------------------------------------
# 8. HANDLE MISSING CUSTOMER LAST NAMES
# ------------------------------------------------------------

# Some customer last names are missing
# Instead of deleting the complete records, replace missing names
# with 'Unknown' because other order information is still valuable
df["customer_lname"] = df["customer_lname"].fillna("Unknown")

print("\nMissing customer last names handled.")


# ------------------------------------------------------------
# 9. HANDLE MISSING CUSTOMER ZIP CODES
# ------------------------------------------------------------

# Customer ZIP codes contain a few missing values
# ZIP code is a location identifier and should not be averaged
# Missing ZIP codes are replaced with 0 as an unknown placeholder
df["customer_zipcode"] = df["customer_zipcode"].fillna(0)

print("Missing customer ZIP codes handled.")


# ------------------------------------------------------------
# 10. CLEAN TEXT COLUMNS
# ------------------------------------------------------------

# Identify all text/string columns in the dataset
text_columns = df.select_dtypes(include=["object", "string"]).columns


# Remove unnecessary leading and trailing spaces
# Example: " India " becomes "India"
for column in text_columns:
    df[column] = df[column].str.strip()

print("\nText columns cleaned successfully.")


# ------------------------------------------------------------
# 11. STANDARDIZE INCONSISTENT COUNTRY NAMES
# ------------------------------------------------------------

# Create a mapping dictionary for inconsistent country names
# This ensures the same naming standard is used during analysis
country_mapping = {
    "Canada": "Canadá",
    "SudAfrica": "Sudáfrica"
}


# Apply country name standardization to order_country
df["order_country"] = df["order_country"].replace(country_mapping)


# Apply the same standardization to customer_country
df["customer_country"] = df["customer_country"].replace(country_mapping)

print("Country names standardized successfully.")


# ------------------------------------------------------------
# 12. CHECK COUNTRY ENCODING
# ------------------------------------------------------------

# Check country values for corrupted encoding characters
# Characters such as 'Ã' may indicate an encoding problem
encoding_issue = df[
    df["order_country"]
    .astype(str)
    .str.contains("Ã", na=False)
]


print("\nRows With Possible Country Encoding Issues:")
print(encoding_issue[["order_country"]].drop_duplicates())


# ------------------------------------------------------------
# 13. CONVERT DATETIME COLUMNS
# ------------------------------------------------------------

# Convert order_datetime into proper Pandas datetime format
df["order_datetime"] = pd.to_datetime(
    df["order_datetime"],
    errors="coerce"
)


# Convert shipping_datetime into proper Pandas datetime format
df["shipping_datetime"] = pd.to_datetime(
    df["shipping_datetime"],
    errors="coerce"
)

print("\nDatetime columns converted successfully.")


# ------------------------------------------------------------
# 14. RECREATE ORDER DATE
# ------------------------------------------------------------

# Extract only the date portion from order_datetime
df["order_date"] = df["order_datetime"].dt.date


# ------------------------------------------------------------
# 15. RECREATE SHIPPING DATE
# ------------------------------------------------------------

# Extract only the date portion from shipping_datetime
df["shipping_date"] = df["shipping_datetime"].dt.date


# ------------------------------------------------------------
# 16. CREATE DATE-BASED ANALYTICAL COLUMNS
# ------------------------------------------------------------

# Extract order year
df["order_year"] = df["order_datetime"].dt.year


# Extract full month name
# Example: January, February, March
df["order_month"] = df["order_datetime"].dt.month_name()


# Extract month number
# Example: January = 1, February = 2
df["order_month_no"] = df["order_datetime"].dt.month


# Extract day of the month
df["order_day"] = df["order_datetime"].dt.day


# Extract weekday name
# Example: Monday, Tuesday, Wednesday
df["order_weekday"] = df["order_datetime"].dt.day_name()

print("Date analytical columns recreated successfully.")


# ------------------------------------------------------------
# 17. CHECK NEGATIVE PROFIT RECORDS
# ------------------------------------------------------------

# Negative profit values are NOT automatically removed
# They may represent genuine loss-making orders
# These records are useful for profitability analysis
negative_profit_count = (
    df["order_profit_per_order"] < 0
).sum()


print("\nNegative Profit Records:", negative_profit_count)


# ------------------------------------------------------------
# 18. VALIDATE UNIQUE BUSINESS IDENTIFIERS
# ------------------------------------------------------------

# Count unique customer IDs
unique_customers = df["customer_id"].nunique()


# Count unique order IDs
unique_orders = df["order_id"].nunique()


# Count unique product IDs
unique_products = df["product_card_id"].nunique()


print("\nUnique Customers:", unique_customers)
print("Unique Orders:", unique_orders)
print("Unique Products:", unique_products)


# ------------------------------------------------------------
# 19. FINAL DATA QUALITY CHECK
# ------------------------------------------------------------

# Check final dataset size
print("\nFinal Dataset Shape:")
print(df.shape)


# Check remaining missing values
print("\nRemaining Missing Values:")
final_missing = df.isnull().sum()
print(final_missing[final_missing > 0])


# Check duplicate rows again
print("\nFinal Duplicate Rows:")
print(df.duplicated().sum())


# Check final data types
print("\nFinal Data Types:")
print(df.dtypes)


# ------------------------------------------------------------
# 20. VALIDATE ORDER COUNTRY VALUES
# ------------------------------------------------------------

# Display all unique country values after cleaning
print("\nUnique Order Countries:")
print(
    sorted(
        df["order_country"]
        .dropna()
        .unique()
    )
)


# ------------------------------------------------------------
# 21. SAVE FINAL FABRIC-READY DATASET
# ------------------------------------------------------------

# Save the final cleaned dataset using UTF-8 encoding
# utf-8-sig helps Excel and other Microsoft tools correctly
# recognize accented and special characters
df.to_csv(
    "DataCoSupplyChain_Final_Cleaned.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n====================================================")
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("====================================================")

print(
    "Final File Saved As: "
    "DataCoSupplyChain_Final_Cleaned.csv"
)