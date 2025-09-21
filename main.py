import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import networkx as nx

# Generate synthetic customer data
np.random.seed(42)
n_customers = 100

data = {
    'customer_id': range(1, n_customers + 1),
    'latitude': np.random.uniform(34, 42, n_customers),  # Example latitude range
    'longitude': np.random.uniform(-118, -71, n_customers),  # Example longitude range
    'age': np.random.randint(18, 70, n_customers),
    'usage': np.random.randint(50, 500, n_customers),
    'social_connections': np.random.randint(0, 10, n_customers),
    'churned': np.random.choice([0, 1], n_customers, p=[0.8, 0.2])  # 20% churn rate
}

df = pd.DataFrame(data)

# Geolocation:  Approximate city from coordinates (simplified)
def get_approximate_city(lat, lon):
    # In a real application, use a geocoding service (e.g., geopy)
    # This is a placeholder for demonstration purposes
    if 37 < lat < 38 and -123 < lon < -122:
        return "San Francisco"
    elif 34 < lat < 35 and -119 < lon < -117:
        return "Los Angeles"
    elif 40 < lat < 41 and -75 < lon < -73:
        return "New York"
    else:
        return "Other"

df['city'] = df.apply(lambda row: get_approximate_city(row['latitude'], row['longitude']), axis=1)

# Social Network Influence (simplified)
# Create a simple social network graph
G = nx.Graph()
for i in range(n_customers):
    G.add_node(i+1)

# Add some random connections
for i in range(n_customers):
    for j in range(i+1, n_customers):
        if np.random.rand() < 0.05:  # 5% chance of connection
            G.add_edge(i+1, j+1)

# Calculate degree centrality as a measure of influence
degree_centrality = nx.degree_centrality(G)
df['social_influence'] = df['customer_id'].map(degree_centrality)

# Preprocessing
label_encoder = LabelEncoder()
df['city'] = label_encoder.fit_transform(df['city'])

# Feature Engineering (example: combine usage and social influence)
df['usage_influence'] = df['usage'] * df['social_influence']

# Split data
X = df[['latitude', 'longitude', 'age', 'usage', 'social_connections', 'city', 'social_influence', 'usage_influence']]
y = df['churned']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Model Training
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# Prediction
y_pred = model.predict(X_test)

# Evaluation
print("Accuracy:", accuracy_score(y_test, y_pred))
print("Classification Report:\n", classification_report(y_test, y_pred))

# Example of predicting churn probability for a new customer
new_customer = pd.DataFrame({
    'latitude': [34.0522],
    'longitude': [-118.2437],
    'age': [30],
    'usage': [200],
    'social_connections': [5],
    'city': [label_encoder.transform(['Los Angeles'])[0]], # Encode the city
    'social_influence': [0.02],
    'usage_influence': [4]
})

churn_probability = model.predict_proba(new_customer)[0, 1]
print(f"Predicted churn probability for new customer: {churn_probability:.2f}")