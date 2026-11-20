const dbName = "retail_fulfilment_db";
const retailDb = db.getSiblingDB(dbName);

// 1. Clean slate & seed sample orders collection
retailDb.vw_order_status_counts.drop();
retailDb.orders.drop();

retailDb.orders.insertMany([
  { orderId: 10001, customerId: 1, status: "PENDING",   totalAmount: 6500.0, createdAt: new Date("2026-11-14T10:00:00Z") },
  { orderId: 10002, customerId: 2, status: "PENDING",   totalAmount: 6500.0, createdAt: new Date("2026-11-16T11:30:00Z") },
  { orderId: 10003, customerId: 3, status: "PENDING",   totalAmount: 3600.0, createdAt: new Date("2026-11-19T09:15:00Z") },
  { orderId: 10004, customerId: 1, status: "CONFIRMED", totalAmount: 7500.0, createdAt: new Date("2026-11-20T08:00:00Z") },
  { orderId: 10005, customerId: 2, status: "SHIPPED",   totalAmount: 2500.0, createdAt: new Date("2026-11-15T14:20:00Z") },
  { orderId: 10006, customerId: 3, status: "SHIPPED",   totalAmount: 4200.0, createdAt: new Date("2026-11-17T16:45:00Z") },
  { orderId: 10007, customerId: 1, status: "DELIVERED", totalAmount: 4500.0, createdAt: new Date("2026-11-10T12:00:00Z") },
  { orderId: 10008, customerId: 2, status: "CANCELLED", totalAmount: 1800.0, createdAt: new Date("2026-11-12T17:10:00Z") }
]);

// 2. Create the MongoDB View using db.createView(viewName, sourceCollection, pipeline)
retailDb.createView(
  "vw_order_status_counts",
  "orders",
  [
    {
      $group: {
        _id: "$status",
        orderCount: { $sum: 1 },
        totalRevenue: { $sum: "$totalAmount" },
        avgOrderValue: { $avg: "$totalAmount" }
      }
    },
    {
      $project: {
        _id: 0,
        orderStatus: "$_id",
        orderCount: 1,
        totalRevenue: { $round: ["$totalRevenue", 2] },
        avgOrderValue: { $round: ["$avgOrderValue", 2] }
      }
    },
    {
      $sort: { orderCount: -1, orderStatus: 1 }
    }
  ]
);

print("=== QUERYING MONGODB VIEW: vw_order_status_counts ===");
printjson(retailDb.vw_order_status_counts.find().toArray());

// 3. Demonstrate that MongoDB views are strictly read-only
print("\n=== ATTEMPTING WRITE ON MONGODB VIEW (EXPECTED ERROR) ===");
try {
  retailDb.vw_order_status_counts.insertOne({ orderStatus: "TEST", orderCount: 1 });
} catch (err) {
  print("Expected Error on View Write: " + err.message);
}

// 4. Insert a new PENDING order into the base collection and re-query the view (dynamic computation)
retailDb.orders.insertOne({
  orderId: 10009, customerId: 3, status: "PENDING", totalAmount: 5000.0, createdAt: new Date()
});

print("\n=== RE-QUERYING VIEW AFTER BASE COLLECTION INSERT (PENDING COUNT = 4) ===");
printjson(retailDb.vw_order_status_counts.find({ orderStatus: "PENDING" }).toArray());

// OUTPUT

// === QUERYING MONGODB VIEW: vw_order_status_counts ===
// [
//   {
//     orderCount: 3,
//     orderStatus: 'PENDING',
//     totalRevenue: 16600,
//     avgOrderValue: 5533.33
//   },
//   {
//     orderCount: 2,
//     orderStatus: 'SHIPPED',
//     totalRevenue: 6700,
//     avgOrderValue: 3350
//   },
//   {
//     orderCount: 1,
//     orderStatus: 'CANCELLED',
//     totalRevenue: 1800,
//     avgOrderValue: 1800
//   },
//   {
//     orderCount: 1,
//     orderStatus: 'CONFIRMED',
//     totalRevenue: 7500,
//     avgOrderValue: 7500
//   },
//   {
//     orderCount: 1,
//     orderStatus: 'DELIVERED',
//     totalRevenue: 4500,
//     avgOrderValue: 4500
//   }
// ]

// === ATTEMPTING WRITE ON MONGODB VIEW (EXPECTED ERROR) ===
// Expected Error on View Write: Namespace retail_fulfilment_db.vw_order_status_counts is a view, not a collection

// === RE-QUERYING VIEW AFTER BASE COLLECTION INSERT (PENDING COUNT = 4) ===
// [
//   {
//     orderCount: 4,
//     orderStatus: 'PENDING',
//     totalRevenue: 21600,
//     avgOrderValue: 5400
//   }
// ]


