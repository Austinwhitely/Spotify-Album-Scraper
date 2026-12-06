import os
import csv
import pandas as pd


Class DataProcessor():
    
    def spotify_cleaner(self, path: str):
        df = pd.read_csv(f"{path}.csv")
        
        df_manual = df[df.isna().any(axis=1)]
        df_clean = df.dropna()
        
