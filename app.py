from flask import Flask, render_template
from db import get_connection

app = Flask(__name__)

@app.route("/")
def index():
    conn = get_connection()
    cursor = conn.cursor()

    sorgu = """
        SELECT
            s.ShipmentID,
            s.TrackingNumber,
            sender.FullName AS SenderName,
            sender.IsoCode AS SenderCountry,
            receiver.FullName AS ReceiverName,
            receiver.IsoCode AS ReceiverCountry,
            sa.TypeName AS ShipmentType,
            s.Weight,
            ISNULL(sc.Description, 'Kayıt Oluşturuldu') AS CurrentStatus,
            ISNULL(h.HubName, ISNULL(k.FullName, '-')) AS CurrentLocation
        FROM Sendungen s
        INNER JOIN Kunden sender ON s.SenderID = sender.CustomerID
        INNER JOIN Kunden receiver ON s.ReceiverID = receiver.CustomerID
        INNER JOIN Sendungsarten sa ON s.TypeID = sa.TypeID
        OUTER APPLY (
            SELECT TOP 1 tl.StatusCodeID, tl.HubID, tl.CourierID
            FROM Tracking_Logs tl
            WHERE tl.ShipmentID = s.ShipmentID
            ORDER BY tl.LogTime DESC, tl.LogID DESC
        ) latest_log
        LEFT JOIN Statuscodes sc ON latest_log.StatusCodeID = sc.StatusCodeID
        LEFT JOIN Hubs h ON latest_log.HubID = h.HubID
        LEFT JOIN Kuriere k ON latest_log.CourierID = k.CourierID
        ORDER BY s.CreatedDate DESC
    """

    cursor.execute(sorgu)
    kargolar = cursor.fetchall()
    conn.close()

    return render_template("index.html", kargolar=kargolar)

if __name__ == "__main__":
    app.run(debug=True)