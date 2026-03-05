# generate_crime_csv_small.py
# Generates ~360 rows CSV only

import csv
import random
from pathlib import Path

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)
csv_path = data_dir / "crime_data.csv"

states_cities = {
    "Maharashtra": ["Mumbai","Pune","Nagpur"],
    "Karnataka": ["Bengaluru","Mysuru","Mangalore"],
    "Tamil Nadu": ["Chennai","Coimbatore","Madurai"],
    "Delhi": ["New Delhi"],
    "Uttar Pradesh": ["Lucknow","Kanpur","Varanasi"],
    "Telangana": ["Hyderabad","Warangal","Nizamabad"],
    "Gujarat": ["Ahmedabad","Surat","Vadodara"],
    "Kerala": ["Kochi","Thrissur"],
    "Rajasthan": ["Jaipur","Udaipur","Jodhpur"],
    "West Bengal": ["Kolkata","Howrah","Siliguri"]
}

city_coords = {
    "Mumbai": (19.0760,72.8777),"Pune":(18.5204,73.8567),"Nagpur":(21.1458,79.0882),
    "Bengaluru":(12.9716,77.5946),"Mysuru":(12.2958,76.6394),"Mangalore":(12.9141,74.8560),
    "Chennai":(13.0827,80.2707),"Coimbatore":(11.0168,76.9558),"Madurai":(9.9252,78.1198),
    "New Delhi":(28.6139,77.2090),"North Delhi":(28.7041,77.1025),"South Delhi":(28.5245,77.1855),
    "Lucknow":(26.8467,80.9462),"Kanpur":(26.4499,80.3319),"Varanasi":(25.3176,82.9739),
    "Hyderabad":(17.3850,78.4867),"Warangal":(17.9689,79.5941),"Nizamabad":(18.6724,78.0941),
    "Ahmedabad":(23.0225,72.5714),"Surat":(21.1702,72.8311),"Vadodara":(22.3072,73.1812),
    "Kochi":(9.9312,76.2673),"Kozhikode":(11.2588,75.7804),"Thrissur":(10.5276,76.2144),    
    "Jaipur":(26.9124,75.7873),"Udaipur":(24.5854,73.7125),"Jodhpur":(26.2389,73.0243),
    "Kolkata":(22.5726,88.3639),"Howrah":(22.5958,88.2636),"Siliguri":(26.7271,88.3953),
}

months = ["January","February","March","April","May","June","July","August","September"]
year = 2024

rows = []
random.seed(10)

for state, cities in states_cities.items():
    for city in cities:
        
        base = 40 if city in ["Mumbai","Bengaluru","Chennai","Hyderabad","Kolkata","New Delhi"] else 20
        lat, lon = city_coords.get(city, (22.5, 78.5))

        for idx, month in enumerate(months):
            seasonal = [10,12,16,18,22,28,25,18,16,14,12,10][idx]
            noise = random.randint(-6, 6)
            count = max(5, base + seasonal + noise)

            rows.append([
                state, city, year, month, "General Crime",
                count, lat, lon
            ])

with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["State","City","Year","Month","Crime_Type","Crime_Count","Latitude","Longitude"])
    writer.writerows(rows)

print("Generated small CSV with", len(rows), "rows at:", csv_path)
