import pandas as pd

def preprocess_data(df):
    df = df.drop_duplicates()
    df['Crime_Count'] = df['Crime_Count'].fillna(0)
    df['Month'] = df['Month'].astype(int)
    df['Year'] = df['Year'].astype(int)
    return df
