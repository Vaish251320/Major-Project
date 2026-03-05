def add_indian_context_features(df):
    # Example: mark festival months (just example)
    festival_months = [1, 4, 8, 10]
    df['Festival_Month'] = df['Month'].apply(lambda x: 1 if x in festival_months else 0)
    return df
