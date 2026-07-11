import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

# 1. Load the dataset
df = pd.read_csv("blood_data.csv")

# 2. Split features and labels
X = df.drop("Prediction", axis=1)   # Make sure this matches your CSV
y = df["Prediction"]

# Drop rows where label is NaN
not_null_idx = y.notnullz()
X = X.loc[not_null_idx]
y = y.loc[not_null_idx]

# Handle missing values by filling with median
X = X.fillna(X.median())

# 3. Split into train and test data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Train the ML model
model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# 5. Test the model
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"✅ Model trained successfully! Accuracy: {acc*100:.2f}%")

# 6. Save the model to a file
joblib.dump(model, "ml_model.pkl")
print("📁 Model saved as ml_model.pkl")
