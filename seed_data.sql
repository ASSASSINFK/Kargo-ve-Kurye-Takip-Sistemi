-- 1. Ülkeler (Laender)
IF NOT EXISTS (SELECT 1 FROM Laender WHERE IsoCode = 'TR') INSERT INTO Laender (IsoCode, CountryName) VALUES ('TR', 'Türkiye');
IF NOT EXISTS (SELECT 1 FROM Laender WHERE IsoCode = 'DE') INSERT INTO Laender (IsoCode, CountryName) VALUES ('DE', 'Deutschland');
IF NOT EXISTS (SELECT 1 FROM Laender WHERE IsoCode = 'PL') INSERT INTO Laender (IsoCode, CountryName) VALUES ('PL', 'Polen');

-- 2. Durum Kodları (Statuscodes)
IF NOT EXISTS (SELECT 1 FROM Statuscodes WHERE StatusCodeID = 100) INSERT INTO Statuscodes (StatusCodeID, Description) VALUES (100, 'Sipariş Alındı');
IF NOT EXISTS (SELECT 1 FROM Statuscodes WHERE StatusCodeID = 200) INSERT INTO Statuscodes (StatusCodeID, Description) VALUES (200, 'Hub Merkezinde');
IF NOT EXISTS (SELECT 1 FROM Statuscodes WHERE StatusCodeID = 300) INSERT INTO Statuscodes (StatusCodeID, Description) VALUES (300, 'Kurye Dağıtımında');
IF NOT EXISTS (SELECT 1 FROM Statuscodes WHERE StatusCodeID = 400) INSERT INTO Statuscodes (StatusCodeID, Description) VALUES (400, 'Teslim Edildi');

-- 3. Kargo Türleri (Sendungsarten)
IF NOT EXISTS (SELECT 1 FROM Sendungsarten WHERE TypeName = 'Paket') INSERT INTO Sendungsarten (TypeName) VALUES ('Paket');
IF NOT EXISTS (SELECT 1 FROM Sendungsarten WHERE TypeName = 'Dokument') INSERT INTO Sendungsarten (TypeName) VALUES ('Dokument');
IF NOT EXISTS (SELECT 1 FROM Sendungsarten WHERE TypeName = 'Express') INSERT INTO Sendungsarten (TypeName) VALUES ('Express');

-- 4. Operasyon Merkezleri (Hubs)
IF NOT EXISTS (SELECT 1 FROM Hubs WHERE HubName = 'Istanbul Lojistik Hub') INSERT INTO Hubs (HubName, IsoCode) VALUES ('Istanbul Lojistik Hub', 'TR');
IF NOT EXISTS (SELECT 1 FROM Hubs WHERE HubName = 'Berlin Zentral Hub') INSERT INTO Hubs (HubName, IsoCode) VALUES ('Berlin Zentral Hub', 'DE');

-- 5. Müşteriler (Kunden)
IF NOT EXISTS (SELECT 1 FROM Kunden WHERE Email = 'ahmet.yilmaz@example.com')
    INSERT INTO Kunden (FullName, Email, Phone, IsoCode) VALUES ('Ahmet Yılmaz', 'ahmet.yilmaz@example.com', '+90 555 111 2233', 'TR');
IF NOT EXISTS (SELECT 1 FROM Kunden WHERE Email = 'lukas.meyer@example.de')
    INSERT INTO Kunden (FullName, Email, Phone, IsoCode) VALUES ('Lukas Meyer', 'lukas.meyer@example.de', '+49 170 4455667', 'DE');

-- 6. Kuryeler (Kuriere)
IF NOT EXISTS (SELECT 1 FROM Kuriere WHERE VehiclePlate = '34 KRG 01')
    INSERT INTO Kuriere (FullName, VehiclePlate, Phone) VALUES ('Mehmet Demir', '34 KRG 01', '+90 532 999 8877');
IF NOT EXISTS (SELECT 1 FROM Kuriere WHERE VehiclePlate = 'B-LS 2026')
    INSERT INTO Kuriere (FullName, VehiclePlate, Phone) VALUES ('Tobias Weber', 'B-LS 2026', '+49 151 7788990');

-- 7 & 8. Örnek Kargo ve İlk Hareket Logu (Sendungen + Tracking_Logs)
IF NOT EXISTS (SELECT 1 FROM Sendungen WHERE TrackingNumber = 'LS-2026-001')
BEGIN
    DECLARE @SenderID INT = (SELECT TOP 1 CustomerID FROM Kunden WHERE IsoCode = 'TR');
    DECLARE @ReceiverID INT = (SELECT TOP 1 CustomerID FROM Kunden WHERE IsoCode = 'DE');
    DECLARE @TypeID INT = (SELECT TOP 1 TypeID FROM Sendungsarten WHERE TypeName = 'Paket');
    DECLARE @HubID INT = (SELECT TOP 1 HubID FROM Hubs WHERE IsoCode = 'DE');

    INSERT INTO Sendungen (TrackingNumber, SenderID, ReceiverID, TypeID, Weight)
    VALUES ('LS-2026-001', @SenderID, @ReceiverID, @TypeID, 4.50);

    DECLARE @NewShipmentID INT = SCOPE_IDENTITY();
    INSERT INTO Tracking_Logs (ShipmentID, HubID, CourierID, StatusCodeID)
    VALUES (@NewShipmentID, @HubID, NULL, 200);
END