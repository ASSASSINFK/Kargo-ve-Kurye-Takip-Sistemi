
CREATE OR ALTER VIEW vw_AktuelleSendungen AS
SELECT
    s.ShipmentID,
    s.TrackingNumber,
    s.CreatedDate,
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
LEFT JOIN Kuriere k ON latest_log.CourierID = k.CourierID;
GO


CREATE OR ALTER PROCEDURE sp_KargoOlustur
    @TrackingNumber VARCHAR(50),
    @SenderID INT,
    @ReceiverID INT,
    @TypeID INT,
    @Weight DECIMAL(5,2),
    @HubID INT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    BEGIN TRY
        INSERT INTO Sendungen (TrackingNumber, SenderID, ReceiverID, TypeID, Weight)
        VALUES (@TrackingNumber, @SenderID, @ReceiverID, @TypeID, @Weight);

        DECLARE @NewShipmentID INT = SCOPE_IDENTITY();

        INSERT INTO Tracking_Logs (ShipmentID, HubID, CourierID, StatusCodeID)
        VALUES (@NewShipmentID, @HubID, NULL, 100);

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO


CREATE OR ALTER TRIGGER trg_PreventUpdateAfterDelivery
ON Tracking_Logs
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (
        SELECT 1
        FROM inserted i
        WHERE EXISTS (
            SELECT 1
            FROM Tracking_Logs tl
            WHERE tl.ShipmentID = i.ShipmentID
              AND tl.StatusCodeID = 400
              AND tl.LogID < i.LogID
        )
    )
    BEGIN
        RAISERROR('Teslim edilmiş (400) bir kargoya yeni hareket eklenemez!', 16, 1);
        ROLLBACK TRANSACTION;
    END
END;
GO
-- 4. STORED PROCEDURE
CREATE OR ALTER PROCEDURE sp_KargoSil
    @ShipmentID INT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    BEGIN TRY
        DELETE FROM Tracking_Logs WHERE ShipmentID = @ShipmentID;
        DELETE FROM Sendungen WHERE ShipmentID = @ShipmentID;
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO