
import pandas as pd
from pathlib import Path

# Locate the dataset folder
DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

# Load the datasets
generation = pd.read_csv(
    DATA_DIR / "Plant_1_Generation_Data.csv"
)

weather = pd.read_csv(
    DATA_DIR / "Plant_1_Weather_Sensor_Data.csv"
)

# Display all columns
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 150)

# Explore generation data
print("\n===== GENERATION DATA =====")
print(generation.head())
print("\nShape:", generation.shape)
print("\nColumn names:", generation.columns.tolist())
print("\nData types:")
print(generation.dtypes)
print("\nMissing values:")
print(generation.isnull().sum())
print("\nDuplicate rows:", generation.duplicated().sum())

# Explore weather data
print("\n===== WEATHER DATA =====")
print(weather.head())
print("\nShape:", weather.shape)
print("\nColumn names:", weather.columns.tolist())
print("\nData types:")
print(weather.dtypes)
print("\nMissing values:")
print(weather.isnull().sum())
print("\nDuplicate rows:", weather.duplicated().sum())

# Statistical summary
print("\n===== GENERATION STATISTICS =====")
print(generation.describe())

print("\n===== WEATHER STATISTICS =====")
print(weather.describe())
