import pyodbc

SERVER = r"localhost" 
DATABASE = "LogistikSystem"

def get_connection():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)

if __name__ == "__main__":
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'")
        tablo_sayisi = cursor.fetchone()[0]
        print(f"Bağlantı başarılı! LogistikSystem tablo sayısı: {tablo_sayisi}")
        conn.close()
    except Exception as e:
        print("Bağlantı hatası:", e)