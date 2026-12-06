
import pandas as pd
from pathlib import Path

data_folder = Path("data")

for file in data_folder.glob("*.csv"):
    df = pd.read_csv(file)

    print("\n------------------------------")
    print("FILE:", file.name)
    print("ROWS AND COLUMNS:", df.shape)
    print("COLUMN NAMES:", list(df.columns))
    print("\nFIRST 3 RECORDS:")
    print(df.head(3))
