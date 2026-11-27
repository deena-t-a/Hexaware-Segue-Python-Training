const dbName = "retail_audit_db";
const retailDb = db.getSiblingDB(dbName);

// 1. Reset & create `products` collection with Change Stream Pre- and Post-Images enabled
retailDb.products.drop();
retailDb.createCollection("products", {
  changeStreamPreAndPostImages: { enabled: true }
});

retailDb.products.insertMany([
  { _id: 101, sku: "SKU-KB-01", name: "Mechanical Gaming Keyboard", costPrice: 2200.0, sellingPrice: 3499.0, stock: 25 },
  { _id: 102, sku: "SKU-MS-02", name: "Ergonomic Wireless Mouse",   costPrice: 1100.0, sellingPrice: 1899.0, stock: 40 }
]);

// 2. Define Change Stream aggregation pipeline filtering ONLY updates to `sellingPrice`
const pipeline = [
  {
    $match: {
      operationType: "update",
      "updateDescription.updatedFields.sellingPrice": { $exists: true }
    }
  }
];

// 3. Open the Change Stream cursor with fullDocument and fullDocumentBeforeChange
const changeStream = retailDb.products.watch(pipeline, {
  fullDocument: "updateLookup",
  fullDocumentBeforeChange: "whenAvailable"
});

print("=== CHANGE STREAM OPENED ON `products` COLLECTION ===");

// 4. Perform sample updates (2 price changes + 1 stock-only update that should be ignored)
retailDb.products.updateOne({ _id: 101 }, { $set: { sellingPrice: 3299.0 } });
retailDb.products.updateOne({ _id: 102 }, { $set: { stock: 38 } }); // Non-price update (filtered out)
retailDb.products.updateOne({ _id: 102 }, { $set: { sellingPrice: 1749.0 } });

// 5. Read the captured price change events from the Change Stream
let eventsCaptured = 0;
while (eventsCaptured < 2 && changeStream.hasNext()) {
  const event = changeStream.next();
  eventsCaptured++;

  const oldPrice = event.fullDocumentBeforeChange ? event.fullDocumentBeforeChange.sellingPrice : "N/A";
  const newPrice = event.fullDocument.sellingPrice;

  print(`\n[PRICE CHANGE EVENT #${eventsCaptured}]`);
  print(`  Cluster Time : ${event.clusterTime}`);
  print(`  Product ID   : ${event.documentKey._id} (${event.fullDocument.sku})`);
  print(`  Old Price    : ${oldPrice}`);
  print(`  New Price    : ${newPrice}`);
  print(`  Delta        : ${newPrice - oldPrice}`);
}

changeStream.close();
print("\n=== CHANGE STREAM CLOSED CLEANLY ===");