import pandas as pd
from sklearn.linear_model import LinearRegression
from .models import Transaction

def predict_next_month():
    transactions = Transaction.objects.all()
    if transactions.count() < 10: #Require min trasaction count
        return None
    df = pd.DataFrame(list(transactions.values("amount", "date")))
    df["date"] = pd.to_datetime(df["date"])
    df["year_month"] = df["date"].dt.to_period("M")
    monthly = (df.groupby("year_month")["amount"].sum().reset_index())
    if len(monthly) < 3:
        return None
    
    monthly["month_index"] = range(len(monthly))

    X = monthly[["month_index"]]
    y = monthly["amount"]

    model = LinearRegression()
    model.fit(X, y)

    next_index = [[len(monthly)]]
    prediction = model.predict(next_index)[0]
    return round(float(prediction), 2)
