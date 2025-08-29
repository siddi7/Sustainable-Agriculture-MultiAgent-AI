import pandas as pd
import os

# Read the farmer advisor dataset
farmer_file = r"d:\Hackathons\Accenture\[Usecase 3] AI for Sustainable Agriculture\farmer_advisor_dataset.csv"
market_file = r"d:\Hackathons\Accenture\[Usecase 3] AI for Sustainable Agriculture\market_researcher_dataset.csv"

print("Reading farmer advisor dataset...")
try:
    farmer_df = pd.read_csv(farmer_file)
    print(f"Farmer dataset shape: {farmer_df.shape}")
    print(f"Farmer dataset columns: {list(farmer_df.columns)}")
    print("First 5 rows of farmer dataset:")
    print(farmer_df.head())
    print("\nFarmer dataset info:")
    print(farmer_df.info())
except Exception as e:
    print(f"Error reading farmer dataset: {e}")

print("\n" + "="*50 + "\n")

print("Reading market researcher dataset...")
try:
    market_df = pd.read_csv(market_file)
    print(f"Market dataset shape: {market_df.shape}")
    print(f"Market dataset columns: {list(market_df.columns)}")
    print("First 5 rows of market dataset:")
    print(market_df.head())
    print("\nMarket dataset info:")
    print(market_df.info())
except Exception as e:
    print(f"Error reading market dataset: {e}")
