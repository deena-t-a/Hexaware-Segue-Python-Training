
USE FoodExpressDB;
GO

-- Prevent accidental duplicate seed data.
-- Run this script only when the tables are empty.
IF EXISTS (SELECT 1 FROM Customer)
   OR EXISTS (SELECT 1 FROM Restaurant)
   OR EXISTS (SELECT 1 FROM Rider)
   OR EXISTS (SELECT 1 FROM MenuItem)
   OR EXISTS (SELECT 1 FROM Orders)
   OR EXISTS (SELECT 1 FROM OrderItem)
BEGIN
    THROW 50001, 'Seed data already exists. Do not run this script again.', 1;
END;
GO

-- =============================================
-- 1. INSERT 10 CUSTOMERS
-- =============================================

INSERT INTO Customer (FirstName, LastName, Phone, Address)
VALUES
('Arun', 'Kumar', '+919876500001', 'Anna Nagar, Chennai'),
('Priya', 'Sharma', '+919876500002', 'Velachery, Chennai'),
('Rahul', 'Menon', '+919876500003', 'Adyar, Chennai'),
('Divya', 'Rajan', '+919876500004', 'Tambaram, Chennai'),
('Karthik', 'Suresh', '+919876500005', 'T Nagar, Chennai'),
('Meera', 'Nair', '+919876500006', 'Porur, Chennai'),
('Vijay', 'Anand', '+919876500007', 'OMR, Chennai'),
('Ananya', 'Krishnan', '+919876500008', 'Mylapore, Chennai'),
('Sanjay', 'Rao', '+919876500009', 'Guindy, Chennai'),
('Kavya', 'Iyer', '+919876500010', 'Perungudi, Chennai');
GO

-- =============================================
-- 2. INSERT 10 RESTAURANTS
-- =============================================

INSERT INTO Restaurant (Name, Cuisine, City, CapacityPerHour)
VALUES
('Spice Garden', 'South Indian', 'Chennai', 40),
('Urban Tandoor', 'North Indian', 'Chennai', 35),
('Wok Express', 'Chinese', 'Chennai', 30),
('Dosa Junction', 'South Indian', 'Chennai', 50),
('Pasta House', 'Italian', 'Chennai', 25),
('Burger Bay', 'Fast Food', 'Chennai', 45),
('Coastal Kitchen', 'Seafood', 'Chennai', 20),
('Green Bowl', 'Healthy Food', 'Chennai', 30),
('The Biryani Spot', 'Biryani', 'Chennai', 40),
('Sweet Treats', 'Desserts', 'Chennai', 25);
GO

-- =============================================
-- 3. INSERT 10 RIDERS
-- =============================================
-- Status is intentionally omitted to test DEFAULT 'Offline'.

INSERT INTO Rider (FirstName, LastName, VehicleType)
VALUES
('Ramesh', 'Kumar', 'Bike'),
('Suresh', 'Babu', 'Scooter'),
('Manoj', 'Raj', 'Bike'),
('Deepak', 'Singh', 'Bicycle'),
('Ajith', 'Kannan', 'Bike'),
('Naveen', 'Das', 'Scooter'),
('Prakash', 'Ravi', 'Bike'),
('Hari', 'Krishnan', 'Bicycle'),
('Gokul', 'Mohan', 'Bike'),
('Surya', 'Prasad', 'Scooter');
GO

-- =============================================
-- 4. INSERT 20 MENU ITEMS
-- 2 menu items per restaurant
-- =============================================

WITH RestaurantMap AS (
    SELECT
        RestaurantID,
        ROW_NUMBER() OVER (ORDER BY RestaurantID) AS RestaurantNo
    FROM Restaurant
)
INSERT INTO MenuItem (RestaurantID, ItemName, Price)
SELECT
    r.RestaurantID,
    m.ItemName,
    m.Price
FROM RestaurantMap r
CROSS APPLY (
    VALUES
        (1, 'Mini Meals', 120.00),
        (2, 'Special Meals', 180.00),
        (3, 'Paneer Tikka', 220.00),
        (4, 'Butter Naan', 45.00),
        (5, 'Veg Fried Rice', 150.00),
        (6, 'Chicken Noodles', 190.00),
        (7, 'Ghee Roast Dosa', 110.00),
        (8, 'Masala Dosa', 90.00),
        (9, 'Alfredo Pasta', 240.00),
        (10, 'Margherita Pizza', 260.00),
        (11, 'Classic Burger', 130.00),
        (12, 'Cheese Burger', 170.00),
        (13, 'Fish Fry', 280.00),
        (14, 'Prawn Rice', 250.00),
        (15, 'Veg Salad Bowl', 140.00),
        (16, 'Protein Bowl', 210.00),
        (17, 'Chicken Biryani', 230.00),
        (18, 'Veg Biryani', 160.00),
        (19, 'Chocolate Brownie', 100.00),
        (20, 'Vanilla Ice Cream', 80.00)
) AS m(ItemNo, ItemName, Price)
WHERE m.ItemNo IN ((r.RestaurantNo * 2) - 1, r.RestaurantNo * 2);
GO

-- =============================================
-- 5. INSERT 200 ORDERS
-- =============================================

WITH Numbers AS (
    SELECT TOP (200)
        ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS n
    FROM sys.all_objects a
    CROSS JOIN sys.all_objects b
),
CustomerMap AS (
    SELECT
        CustomerID,
        ROW_NUMBER() OVER (ORDER BY CustomerID) AS rn
    FROM Customer
),
RestaurantMap AS (
    SELECT
        RestaurantID,
        ROW_NUMBER() OVER (ORDER BY RestaurantID) AS rn
    FROM Restaurant
),
RiderMap AS (
    SELECT
        RiderID,
        ROW_NUMBER() OVER (ORDER BY RiderID) AS rn
    FROM Rider
)
INSERT INTO Orders
    (CustomerID, RestaurantID, RiderID, OrderDate, Status, TotalAmount)
SELECT
    c.CustomerID,
    r.RestaurantID,

    -- Every fourth order is initially unassigned.
    CASE
        WHEN n.n % 4 = 0 THEN NULL
        ELSE rd.RiderID
    END,

    DATEADD(MINUTE, -(n.n * 23), SYSDATETIME()),

    CASE
        WHEN n.n % 10 = 0 THEN 'Cancelled'
        WHEN n.n % 5 = 0 THEN 'Delivered'
        WHEN n.n % 3 = 0 THEN 'Ready'
        WHEN n.n % 2 = 0 THEN 'Preparing'
        ELSE 'Placed'
    END,

    0.00

FROM Numbers n
JOIN CustomerMap c
    ON c.rn = ((n.n - 1) % 10) + 1
JOIN RestaurantMap r
    ON r.rn = ((n.n - 1) % 10) + 1
LEFT JOIN RiderMap rd
    ON rd.rn = ((n.n - 1) % 10) + 1;
GO

-- =============================================
-- 6. INSERT 400 ORDER ITEMS
-- 2 items for each order
-- =============================================

WITH OrderMap AS (
    SELECT
        OrderID,
        RestaurantID,
        ROW_NUMBER() OVER (ORDER BY OrderID) AS OrderNo
    FROM Orders
),
MenuMap AS (
    SELECT
        ItemID,
        RestaurantID,
        ROW_NUMBER() OVER (
            PARTITION BY RestaurantID
            ORDER BY ItemID
        ) AS ItemNo
    FROM MenuItem
)
INSERT INTO OrderItem (OrderID, ItemID, Quantity)
SELECT
    o.OrderID,
    m.ItemID,
    1 + ((o.OrderNo + item.[LineNo]) % 3)
FROM OrderMap o
CROSS JOIN (VALUES (1), (2)) AS item([LineNo])
JOIN MenuMap m
    ON m.RestaurantID = o.RestaurantID
    AND m.ItemNo = item.[LineNo];
GO

-- =============================================
-- 7. UPDATE ORDER TOTALS
-- Calculate totals from actual order items.
-- =============================================

UPDATE o
SET o.TotalAmount = totals.CalculatedTotal
FROM Orders o
JOIN (
    SELECT
        oi.OrderID,
        SUM(oi.Quantity * mi.Price) AS CalculatedTotal
    FROM OrderItem oi
    JOIN MenuItem mi
        ON mi.ItemID = oi.ItemID
    GROUP BY oi.OrderID
) totals
    ON totals.OrderID = o.OrderID;
GO

PRINT 'FoodExpress sample data inserted successfully.';
GO
