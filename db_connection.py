import pyodbc

def get_connection():
    try:
        connection = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=localhost;"
            "DATABASE=FakeJobDetectionDB;"
            "Trusted_Connection=yes;"
        )

        return connection

    except Exception as error:
        print("Database connection failed:", error)
        return None


if __name__ == "__main__":
    conn = get_connection()

    if conn:
        print("SQL Server Connected Successfully!")
        conn.close()