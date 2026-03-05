# modules/hotspot.py
import pandas as pd
from sklearn.cluster import DBSCAN
import numpy as np

def find_hotspots(df, eps_km=10, min_samples=5):
    """
    Find hotspots using DBSCAN on latitude/longitude.
    eps_km: approximate radius in kilometers for neighborhood (converted to degrees).
    Returns: (df_with_cluster_labels, clusters_summary_df)
    clusters_summary columns: cluster, center_lat, center_lon, count
    """
    eps_deg = eps_km / 111.0  # rough conversion
    coords = df[['Latitude','Longitude']].to_numpy()
    db = DBSCAN(eps=eps_deg, min_samples=min_samples, metric='euclidean').fit(coords)
    labels = db.labels_
    df = df.copy()
    df['cluster'] = labels
    clusters = []
    for lab in sorted(set(labels)):
        if lab == -1:
            continue
        pts = df[df['cluster']==lab][['Latitude','Longitude']].to_numpy()
        center = pts.mean(axis=0)
        clusters.append({
            'cluster': int(lab),
            'center_lat': float(center[0]),
            'center_lon': float(center[1]),
            'count': int(len(pts))
        })
    return df, pd.DataFrame(clusters)
