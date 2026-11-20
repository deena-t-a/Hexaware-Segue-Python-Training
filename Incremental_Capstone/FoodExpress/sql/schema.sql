-- =============================================
-- FoodExpress Project
-- Sprint 1: Database Creation
-- Database: FoodExpressDB
-- SQL Server: 2025
-- =============================================

IF DB_ID(N'FoodExpressDB') IS NULL
BEGIN
    CREATE DATABASE FoodExpressDB;
END
GO

USE FoodExpressDB;
GO

-- 1. CUSTOMER
CREATE TABLE Customer (
    CustomerID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    Phone NVARCHAR(20) NOT NULL,
    Address NVARCHAR(200) NOT NULL,

    CONSTRAINT UQ_Customer_Phone UNIQUE (Phone)
);
GO

-- 2. RESTAURANT
CREATE TABLE Restaurant (
    RestaurantID INT IDENTITY(1,1) PRIMARY KEY,
    Name NVARCHAR(100) NOT NULL,
    Cuisine NVARCHAR(50) NOT NULL,
    City NVARCHAR(50) NOT NULL,
    CapacityPerHour INT NOT NULL,

    CONSTRAINT CK_Restaurant_Capacity
        CHECK (CapacityPerHour > 0)
);
GO

-- 3. RIDER
CREATE TABLE Rider (
    RiderID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    VehicleType NVARCHAR(20) NOT NULL,
    Status NVARCHAR(20) NOT NULL
        CONSTRAINT DF_Rider_Status DEFAULT 'Offline'
);
GO

-- 4. MENU ITEM
CREATE TABLE MenuItem (
    ItemID INT IDENTITY(1,1) PRIMARY KEY,
    RestaurantID INT NOT NULL,
    ItemName NVARCHAR(100) NOT NULL,
    Price DECIMAL(10,2) NOT NULL,

    CONSTRAINT CK_MenuItem_Price
        CHECK (Price >= 0),

    CONSTRAINT FK_MenuItem_Restaurant
        FOREIGN KEY (RestaurantID)
        REFERENCES Restaurant(RestaurantID)
);
GO

-- 5. ORDERS
CREATE TABLE Orders (
    OrderID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    RestaurantID INT NOT NULL,
    RiderID INT NULL,
    OrderDate DATETIME2 NOT NULL,
    Status NVARCHAR(20) NOT NULL
        CONSTRAINT DF_Orders_Status DEFAULT 'Placed',
    TotalAmount DECIMAL(10,2) NOT NULL,

    CONSTRAINT CK_Orders_TotalAmount
        CHECK (TotalAmount >= 0),

    CONSTRAINT FK_Orders_Customer
        FOREIGN KEY (CustomerID)
        REFERENCES Customer(CustomerID),

    CONSTRAINT FK_Orders_Restaurant
        FOREIGN KEY (RestaurantID)
        REFERENCES Restaurant(RestaurantID),

    CONSTRAINT FK_Orders_Rider
        FOREIGN KEY (RiderID)
        REFERENCES Rider(RiderID)
);
GO

-- 6. ORDER ITEM
CREATE TABLE OrderItem (
    OrderItemID INT IDENTITY(1,1) PRIMARY KEY,
    OrderID INT NOT NULL,
    ItemID INT NOT NULL,
    Quantity INT NOT NULL,

    CONSTRAINT CK_OrderItem_Quantity
        CHECK (Quantity > 0),

    CONSTRAINT FK_OrderItem_Orders
        FOREIGN KEY (OrderID)
        REFERENCES Orders(OrderID),

    CONSTRAINT FK_OrderItem_MenuItem
        FOREIGN KEY (ItemID)
        REFERENCES MenuItem(ItemID)
);
GO
