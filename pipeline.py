import pandas as pd
from sqlalchemy import create_engine  
  
df = pd.read_csv('orders.csv ')
print(df)
print(len(df))
df = df.drop_duplicates()
print(df)
print(len(df))

df = df[df["price"] > 0]
print(len(df))

df = df.dropna(subset=["product"])
print(len(df))

engine = create_engine("postgresql+psycopg2://postgres:pass@localhost:5433/postgres")
df.to_sql("orders_clean", engine, if_exists="replace", index=False)
print("saved", len(df), "rows")