
USE FoodExpressDB;
GO

-- 1. UNIQUE constraint: duplicate customer phone
BEGIN TRY
    INSERT INTO Customer
    VALUES ('Test', 'User', '+919876500001', 'Chennai');
    PRINT 'FAIL: Duplicate phone was accepted.';
END TRY
BEGIN CATCH
    PRINT 'PASS: Duplicate phone rejected.';
END CATCH;
GO

-- 2. CHECK constraint: negative menu price
BEGIN TRY
    INSERT INTO MenuItem (RestaurantID, ItemName, Price)
    VALUES (1, 'Invalid Item', -100);
    PRINT 'FAIL: Negative price was accepted.';
END TRY
BEGIN CATCH
    PRINT 'PASS: Negative price rejected.';
END CATCH;
GO

-- 3. CHECK constraint: zero quantity
BEGIN TRY
    INSERT INTO OrderItem (OrderID, ItemID, Quantity)
    VALUES (1, 1, 0);
    PRINT 'FAIL: Zero quantity was accepted.';
END TRY
BEGIN CATCH
    PRINT 'PASS: Zero quantity rejected.';
END CATCH;
GO

-- 4. FOREIGN KEY: invalid restaurant ID
BEGIN TRY
    INSERT INTO MenuItem (RestaurantID, ItemName, Price)
    VALUES (9999, 'Invalid Restaurant Item', 100);
    PRINT 'FAIL: Invalid foreign key was accepted.';
END TRY
BEGIN CATCH
    PRINT 'PASS: Invalid foreign key rejected.';
END CATCH;
GO

-- 5. DEFAULT constraint: Rider status
BEGIN TRANSACTION;

INSERT INTO Rider (FirstName, LastName, VehicleType)
VALUES ('Test', 'Rider', 'Bike');

SELECT TOP 1
    Status AS Expected_Default_Status
FROM Rider
ORDER BY RiderID DESC;

ROLLBACK TRANSACTION;
GO

-- 6. DEFAULT constraint: Order status
BEGIN TRANSACTION;

INSERT INTO Orders
    (CustomerID, RestaurantID, RiderID, OrderDate, TotalAmount)
VALUES
    (1, 1, NULL, SYSDATETIME(), 100);

SELECT TOP 1
    Status AS Expected_Default_Status
FROM Orders
ORDER BY OrderID DESC;

ROLLBACK TRANSACTION;
GO

PRINT 'Constraint verification completed.';
GO
