import pyodbc
from flask import Flask, render_template, request, redirect, url_for, flash
from db import get_connection

app = Flask(__name__)
app.secret_key = "logistik_emerald_secret_key"

@app.route("/")
def index():
    arama = request.args.get("q", "").strip()
    conn = get_connection()
    cursor = conn.cursor()

    if arama:
        cursor.execute(
            """
            SELECT * FROM vw_AktuelleSendungen
            WHERE TrackingNumber LIKE ? OR SenderName LIKE ? OR ReceiverName LIKE ?
            ORDER BY ShipmentID DESC
            """,
            (f"%{arama}%", f"%{arama}%", f"%{arama}%")
        )
    else:
        cursor.execute("SELECT * FROM vw_AktuelleSendungen ORDER BY ShipmentID DESC")

    kargolar = cursor.fetchall()

    # Tüm hareket geçmişini çek (Modal detayları için)
    cursor.execute("""
        SELECT
            tl.ShipmentID,
            tl.LogTime,
            sc.StatusCodeID,
            sc.Description AS StatusDesc,
            ISNULL(h.HubName, '-') AS HubName,
            ISNULL(k.FullName + ' (' + k.VehiclePlate + ')', '-') AS CourierName
        FROM Tracking_Logs tl
        INNER JOIN Statuscodes sc ON tl.StatusCodeID = sc.StatusCodeID
        LEFT JOIN Hubs h ON tl.HubID = h.HubID
        LEFT JOIN Kuriere k ON tl.CourierID = k.CourierID
        ORDER BY tl.LogTime DESC, tl.LogID DESC
    """)
    tum_loglar = cursor.fetchall()

    log_haritasi = {}
    for log in tum_loglar:
        log_haritasi.setdefault(log.ShipmentID, []).append({
            "zaman": log.LogTime.strftime("%d.%m.%Y %H:%M") if log.LogTime else "-",
            "kod": log.StatusCodeID,
            "durum": log.StatusDesc,
            "hub": log.HubName,
            "kurye": log.CourierName
        })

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
        log_haritasi=log_haritasi,
        kunden=kunden,
        sendungsarten=sendungsarten,
        hubs=hubs,
        kuriere=kuriere,
        statuscodes=statuscodes,
        toplam_kargo=toplam_kargo,
        dagitimda=dagitimda,
        teslim_edilen=teslim_edilen,
        arama=arama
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
    try:
        cursor.execute(
            "EXEC sp_KargoOlustur ?, ?, ?, ?, ?, ?",
            (tracking_number, sender_id, receiver_id, type_id, weight, hub_id)
        )
        conn.commit()
        flash(f"{tracking_number} kodlu kargo Stored Procedure (sp_KargoOlustur) ile oluşturuldu.", "success")
    except pyodbc.Error as e:
        conn.rollback()
        flash(f"Kargo eklenemedi: {e.args[1]}", "danger")
    finally:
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
    try:
        cursor.execute(
            """
            INSERT INTO Tracking_Logs (ShipmentID, HubID, CourierID, StatusCodeID)
            VALUES (?, ?, ?, ?)
            """,
            (shipment_id, hub_id, courier_id, status_code_id)
        )
        conn.commit()
        flash("Yeni kargo hareketi Tracking_Logs tablosuna kaydedildi.", "success")
    except pyodbc.Error as e:
        conn.rollback()
        flash(f"SQL Trigger Engeli: {e.args[1]}", "danger")
    finally:
        conn.close()

    return redirect(url_for("index"))

@app.route("/yonetim", methods=["GET", "POST"])
def yonetim():
    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        form_tipi = request.form.get("form_tipi")
        try:
            if form_tipi == "musteri":
                cursor.execute(
                    "INSERT INTO Kunden (FullName, Email, Phone, IsoCode) VALUES (?, ?, ?, ?)",
                    (
                        request.form["full_name"].strip(),
                        request.form["email"].strip(),
                        request.form["phone"].strip(),
                        request.form["iso_code"]
                    )
                )
                conn.commit()
                flash("Yeni müşteri kaydı eklendi.", "success")
            elif form_tipi == "kurye":
                cursor.execute(
                    "INSERT INTO Kuriere (FullName, VehiclePlate, Phone) VALUES (?, ?, ?)",
                    (
                        request.form["full_name"].strip(),
                        request.form["vehicle_plate"].strip(),
                        request.form["phone"].strip()
                    )
                )
                conn.commit()
                flash("Yeni kurye kaydı eklendi.", "success")
        except pyodbc.Error as e:
            conn.rollback()
            flash(f"Kayıt hatası: {e.args[1]}", "danger")

        conn.close()
        return redirect(url_for("yonetim"))

    cursor.execute("""
        SELECT k.CustomerID, k.FullName, k.Email, k.Phone, l.CountryName, k.IsoCode
        FROM Kunden k
        LEFT JOIN Laender l ON k.IsoCode = l.IsoCode
        ORDER BY k.CustomerID DESC
    """)
    musteriler = cursor.fetchall()

    cursor.execute("SELECT * FROM Kuriere ORDER BY CourierID DESC")
    kuryeler = cursor.fetchall()

    cursor.execute("SELECT IsoCode, CountryName FROM Laender ORDER BY CountryName")
    ulkeler = cursor.fetchall()

    conn.close()
    return render_template("yonetim.html", musteriler=musteriler, kuryeler=kuryeler, ulkeler=ulkeler)

@app.route("/raporlar")
def raporlar():
    conn = get_connection()
    cursor = conn.cursor()

    # Rapor 1: Ülkelere göre giden kargo sayısı ve toplam ağırlık
    cursor.execute("""
        SELECT
            l.CountryName,
            l.IsoCode,
            COUNT(s.ShipmentID) AS KargoSayisi,
            ISNULL(SUM(s.Weight), 0) AS ToplamAgirlik
        FROM Laender l
        LEFT JOIN Kunden k ON l.IsoCode = k.IsoCode
        LEFT JOIN Sendungen s ON k.CustomerID = s.SenderID
        GROUP BY l.CountryName, l.IsoCode
        ORDER BY KargoSayisi DESC
    """)
    ulke_raporu = cursor.fetchall()

    # Rapor 2: Güncel durumlara göre kargo dağılımı (View üzerinden GROUP BY)
    cursor.execute("""
        SELECT
            CurrentStatus,
            COUNT(*) AS Adet,
            ISNULL(SUM(Weight), 0) AS ToplamAgirlik
        FROM vw_AktuelleSendungen
        GROUP BY CurrentStatus
        ORDER BY Adet DESC
    """)
    durum_raporu = cursor.fetchall()

    # Rapor 3: Kurye operasyon sayıları
    cursor.execute("""
        SELECT
            k.FullName,
            k.VehiclePlate,
            COUNT(tl.LogID) AS IslemSayisi
        FROM Kuriere k
        LEFT JOIN Tracking_Logs tl ON k.CourierID = tl.CourierID
        GROUP BY k.FullName, k.VehiclePlate
        ORDER BY IslemSayisi DESC
    """)
    kurye_raporu = cursor.fetchall()

    conn.close()
    return render_template(
        "raporlar.html",
        ulke_raporu=ulke_raporu,
        durum_raporu=durum_raporu,
        kurye_raporu=kurye_raporu
    )
    
@app.route("/kargo-sil/<int:shipment_id>", methods=["POST"])
def kargo_sil(shipment_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("EXEC sp_KargoSil ?", (shipment_id,))
        conn.commit()
        flash("Kargo kaydı ve hareket geçmişi veritabanından silindi.", "warning")
    except pyodbc.Error as e:
        conn.rollback()
        flash(f"Silme hatası: {e.args[1]}", "danger")
    finally:
        conn.close()

    return redirect(url_for("index"))

@app.route("/hublar", methods=["GET", "POST"])
def hublar():
    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        form_tipi = request.form.get("form_tipi")
        try:
            if form_tipi == "ulke":
                cursor.execute(
                    "INSERT INTO Laender (IsoCode, CountryName) VALUES (?, ?)",
                    (
                        request.form["iso_code"].strip().upper(),
                        request.form["country_name"].strip()
                    )
                )
                conn.commit()
                flash("Yeni ülke kaydı (Laender) eklendi.", "success")
            elif form_tipi == "hub":
                cursor.execute(
                    "INSERT INTO Hubs (HubName, IsoCode) VALUES (?, ?)",
                    (
                        request.form["hub_name"].strip(),
                        request.form["iso_code"]
                    )
                )
                conn.commit()
                flash("Yeni aktarma merkezi (Hubs) eklendi.", "success")
        except pyodbc.Error as e:
            conn.rollback()
            flash(f"Kayıt hatası: {e.args[1]}", "danger")
        finally:
            conn.close()

        return redirect(url_for("hublar"))

    cursor.execute("""
        SELECT
            h.HubID,
            h.HubName,
            h.IsoCode,
            l.CountryName,
            COUNT(tl.LogID) AS IslemSayisi
        FROM Hubs h
        LEFT JOIN Laender l ON h.IsoCode = l.IsoCode
        LEFT JOIN Tracking_Logs tl ON h.HubID = tl.HubID
        GROUP BY h.HubID, h.HubName, h.IsoCode, l.CountryName
        ORDER BY h.HubID DESC
    """)
    hub_listesi = cursor.fetchall()

    cursor.execute("SELECT IsoCode, CountryName FROM Laender ORDER BY CountryName")
    ulkeler = cursor.fetchall()

    cursor.execute("SELECT StatusCodeID, Description FROM Statuscodes ORDER BY StatusCodeID")
    durumlar = cursor.fetchall()

    cursor.execute("SELECT TypeID, TypeName FROM Sendungsarten ORDER BY TypeID")
    turler = cursor.fetchall()

    conn.close()
    return render_template(
        "hublar.html",
        hublar=hub_listesi,
        ulkeler=ulkeler,
        durumlar=durumlar,
        turler=turler
    )
    
if __name__ == "__main__":
    app.run(debug=True)