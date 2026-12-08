import pandas as pd
import sqlite3


def run_etl(db_path="warehouse.db", csv_path="orders.csv"):
    df = pd.read_csv(csv_path)
    conn = sqlite3.connect(db_path)
    df.to_sql("raw_orders", conn, if_exists="replace", index=False)

    query = """
        WITH CTE AS
        (
        SELECT *,
        ROW_NUMBER() OVER (PARTITION BY ORDER_ID ORDER BY ORDER_ID) AS RN
        FROM RAW_ORDERS
        )
        SELECT order_id, customer, amount, order_date
        FROM CTE WHERE RN = 1 AND CUSTOMER IS NOT NULL AND AMOUNT > 0
    """

    df_cleaned = pd.read_sql(query, conn)
    df_cleaned.to_sql("clean_orders", conn, if_exists="replace", index=False)
    conn.close()


if __name__ == "__main__":
    run_etl()
    print("ETL finished: warehouse.db created")