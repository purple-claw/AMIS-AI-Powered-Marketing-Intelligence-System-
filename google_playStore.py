import pandas as pd
import numpy as np
import re
import os

INPUT_PATH = "/data/raw/googleplaystore.csv"
OUTPUT_PATH = "/data/processed/processed_play_store.csv"

#I will Write heloer function to process this data quickly and most effcetive way


def clean_installs(installs):
    if pd.isna(installs):
        return 0
    if not isinstance(installs, str) or not re.match(r'^[\d,+]+$', installs):
        return 0
    # Processing Step 1 : Removing + and gap instances
    return int(re.sub(r'[+,]', '', installs))

def clean_size(size):
    if pd.isna(size) or size == "Varies with device":
        return np.nan
    if "M" in size:
        return float(size.replace("M", "")) * 1e6
    elif "k" in size:
        return float(size.replace("k", "")) * 1e3
    else:
        return np.nan

def clean_price(price):
    if pd.isna(price) or price == "0":
        return 0.0
    # Handle non-price values (e.g., 'Everyone' which shouldn't be in Price column)
    if not isinstance(price, str) or not re.match(r'^(\$?\d+\.?\d*|0)$', price):
        return 0.0
    return float(price.replace("$", ""))

def main():
    df = pd.read_csv(INPUT_PATH, on_bad_lines='skip')
    print(f"Original shape: {df.shape}")

    #Processing Step 3 :  Drop duplicates
    df = df.drop_duplicates(subset=['App'])

    #Processing Step 4 : Clean columns
    df['Installs'] = df['Installs'].apply(clean_installs)
    df['Size'] = df['Size'].apply(clean_size)
    df['Price'] = df['Price'].apply(clean_price)
    df['Reviews'] = pd.to_numeric(df['Reviews'], errors='coerce')
    df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')

    #Processing Step 5 : Handle missing ratings 
    df['Rating'] = df['Rating'].fillna(df['Rating'].median())

    #Processing Step 6 : Keep only free apps if needed (optional)
    # Select final columns
    clean_df = df[[
        'App', 'Category', 'Rating', 'Reviews', 'Size',
        'Installs', 'Type', 'Price', 'Content Rating',
        'Genres', 'Last Updated'
    ]].copy()

    #Preprocessing Final Step : Save
    os.makedirs("data/processed", exist_ok=True)
    clean_df.to_csv(OUTPUT_PATH, index=False)
    print(f"Cleaned data saved to {OUTPUT_PATH}")
    print(f"Final shape: {clean_df.shape}")

if __name__ == "__main__":
    main()   