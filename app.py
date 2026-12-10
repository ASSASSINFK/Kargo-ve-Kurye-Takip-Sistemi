from flask import Flask, render_template, request, redirect, url_for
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
            ISNULL(sc.StatusCodeID, 100) AS StatusCodeID,
            ISNULL(sc.Description, 'Sipariş Alındı') AS CurrentStatus,
            ISNULL(h.HubName, ISNULL(k.FullName + ' (' + k.VehiclePlate + ')', '-')) AS CurrentLocation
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
        ORDER BY s.ShipmentID DESC
    """
    cursor.execute(sorgu)
    kargolar = cursor.fetchall()

    cursor.execute("SELECT CustomerID, FullName, IsoCode FROM Kunden ORDER BY FullName")
    kunden = cursor.fetchall()

    cursor.execute("SELECT TypeID, TypeName FROM Sendungsarten ORDER BY TypeID")
    sendungsarten = cursor.fetchall()

    cursor.execute("SELECT HubID, HubName, IsoCode FROM Hubs ORDER BY HubName")
    hubs = cursor.fetchall()

    cursor.execute("SELECT CourierID, FullName, VehiclePlate FROM Kuriere ORDER BY FullName")
    kuriere = cursor.fetchall()

    cursor.execute("SELECT StatusCodeID, Description FROM Statuscodes ORDER BY StatusCodeID")
    statuscodes = cursor.fetchall()

    conn.close()

    toplam_kargo = len(kargolar)
    dagitimda = sum(1 for k in kargolar if k.StatusCodeID == 300)
    teslim_edilen = sum(1 for k in kargolar if k.StatusCodeID == 400)

    return render_template(
        "index.html",
        kargolar=kargolar,
        kunden=kunden,
        sendungsarten=sendungsarten,
        hubs=hubs,
        kuriere=kuriere,
        statuscodes=statuscodes,
        toplam_kargo=toplam_kargo,
        dagitimda=dagitimda,
        teslim_edilen=teslim_edilen
    )

@app.route("/kargo-ekle", methods=["POST"])
def kargo_ekle():
    tracking_number = request.form["tracking_number"].strip()
    sender_id = request.form["sender_id"]
    receiver_id = request.form["receiver_id"]
    type_id = request.form["type_id"]
    weight = request.form["weight"]
    hub_id = request.form["hub_id"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO Sendungen (TrackingNumber, SenderID, ReceiverID, TypeID, Weight)
        OUTPUT INSERTED.ShipmentID
        VALUES (?, ?, ?, ?, ?)
        """,
        (tracking_number, sender_id, receiver_id, type_id, weight)
    )
    yeni_shipment_id = cursor.fetchone()[0]

    cursor.execute(
        """
        INSERT INTO Tracking_Logs (ShipmentID, HubID, CourierID, StatusCodeID)
        VALUES (?, ?, NULL, 100)
        """,
        (yeni_shipment_id, hub_id)
    )

    conn.commit()
    conn.close()
    return redirect(url_for("index"))

@app.route("/durum-guncelle", methods=["POST"])
def durum_guncelle():
    shipment_id = request.form["shipment_id"]
    status_code_id = request.form["status_code_id"]
    hub_id = request.form.get("hub_id") or None
    courier_id = request.form.get("courier_id") or None

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO Tracking_Logs (ShipmentID, HubID, CourierID, StatusCodeID)
        VALUES (?, ?, ?, ?)
        """,
        (shipment_id, hub_id, courier_id, status_code_id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)