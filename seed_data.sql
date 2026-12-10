
DELETE FROM Tracking_Logs;
DELETE FROM Sendungen;
DELETE FROM Kunden;
DELETE FROM Kuriere;
DELETE FROM Hubs;
DELETE FROM Sendungsarten;
DELETE FROM Statuscodes;
DELETE FROM Laender;

DBCC CHECKIDENT ('Sendungen', RESEED, 0);
DBCC CHECKIDENT ('Tracking_Logs', RESEED, 0);
DBCC CHECKIDENT ('Kunden', RESEED, 0);
DBCC CHECKIDENT ('Kuriere', RESEED, 0);
DBCC CHECKIDENT ('Hubs', RESEED, 0);
DBCC CHECKIDENT ('Sendungsarten', RESEED, 0);

-- 1. Ülkeler (Laender)
INSERT INTO Laender (IsoCode, CountryName) VALUES
('DE', 'Deutschland'),
('GB', 'United Kingdom'),
('NL', 'Niederlande'),
('BS', 'Bahamas');

-- 2. Durum Kodları (Statuscodes)
INSERT INTO Statuscodes (StatusCodeID, Description) VALUES
(100, 'Sipariş Alındı'),
(200, 'Hub Merkezinde'),
(300, 'Kurye Dağıtımında'),
(400, 'Teslim Edildi');

-- 3. Kargo Türleri (Sendungsarten)
INSERT INTO Sendungsarten (TypeName) VALUES
('Paket'),
('Dokument'),
('Express'),
('Fracht');

-- 4. Operasyon Merkezleri (Hubs)
INSERT INTO Hubs (HubName, IsoCode) VALUES
('Hamburg Hafen Hub', 'DE'),
('Berlin Zentral Hub', 'DE'),
('Bristol Maritime Hub', 'GB'),
('Nassau Port Hub', 'BS');

-- 5. Müşteriler (Kunden - Assassin's Creed & Alman İsimleri)
INSERT INTO Kunden (FullName, Email, Phone, IsoCode) VALUES
('Edward Kenway', 'edward.kenway@jackdaw-cargo.co.uk', '+44 117 496 0171', 'GB'),
('Adéwalé', 'adewale@freedom-logistics.bs', '+1 242 555 0194', 'BS'),
('Anne Bonny', 'anne.bonny@nassau-trade.bs', '+1 242 555 0148', 'BS'),
('Lukas Meyer', 'lukas.meyer@hanse-logistik.de', '+49 40 7788991', 'DE'),
('Hanna Schneider', 'hanna.schneider@berlin-handel.de', '+49 30 5544332', 'DE');

-- 6. Kuryeler (Kuriere)
INSERT INTO Kuriere (FullName, VehiclePlate, Phone) VALUES
('Haytham Kenway', 'HH-HK 1725', '+49 171 8822334'),
('Stede Bonnet', 'HB-SB 1718', '+49 160 3344556'),
('Tobias Weber', 'B-TW 2026', '+49 151 7788990');

-- 7. Örnek Gönderiler (Sendungen)
INSERT INTO Sendungen (TrackingNumber, SenderID, ReceiverID, TypeID, Weight) VALUES
('LS-2026-101', 1, 4, 1, 12.50), -- Edward Kenway -> Lukas Meyer
('LS-2026-102', 2, 5, 3, 3.20),  -- Adéwalé -> Hanna Schneider
('LS-2026-103', 3, 1, 2, 0.85);  -- Anne Bonny -> Edward Kenway

-- 8. Hareket Logları (Tracking_Logs)
INSERT INTO Tracking_Logs (ShipmentID, HubID, CourierID, StatusCodeID) VALUES
(1, 1, NULL, 200), 
(2, NULL, 3, 300), 
(3, 3, NULL, 400); 