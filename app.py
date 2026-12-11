from flask import Flask, render_template, request
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

app = Flask(__name__)

def train_model():
    rng = np.random.default_rng(12)
    n = 1800
    cost = rng.uniform(50, 1500, n)
    demand = rng.uniform(10, 100, n)
    stock = rng.integers(1, 500, n)
    season = rng.integers(0, 2, n)
    # Synthetic target: cost plus a modest demand/season adjustment
    price = cost * (1.22 + demand/1000 + season*.04) - np.minimum(stock, 200)*.08
    X = pd.DataFrame({"cost":cost, "demand":demand, "stock":stock, "season":season})
    Xtr, Xte, ytr, yte = train_test_split(X, price, test_size=.2, random_state=42)
    model = RandomForestRegressor(n_estimators=120, random_state=42)
    model.fit(Xtr, ytr)
    return model, mean_absolute_error(yte, model.predict(Xte))

model, mae = train_model()

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    if request.method == "POST":
        try:
            row = pd.DataFrame([{
                "cost": float(request.form["cost"]),
                "demand": float(request.form["demand"]),
                "stock": int(request.form["stock"]),
                "season": int(request.form["season"])
            }])
            if row.iloc[0]["cost"] <= 0 or not 0 <= row.iloc[0]["demand"] <= 100 or row.iloc[0]["stock"] < 0:
                raise ValueError()
            price = float(model.predict(row)[0])
            result = {"price": round(max(price, float(row.iloc[0]["cost"])), 2)}
        except (ValueError, KeyError):
            result = {"error": "Enter valid values. Cost must be positive; demand must be 0–100; stock cannot be negative."}
    return render_template("index.html", title="PricePulse", result=result, mae=round(mae,2))

if __name__ == "__main__":
    app.run(debug=True)
