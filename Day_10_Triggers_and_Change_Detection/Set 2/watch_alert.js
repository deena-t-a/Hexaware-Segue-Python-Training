const dbName = "bank_security_db";
const secDb = db.getSiblingDB(dbName);

// 1. Clean slate
secDb.fraud_alerts.drop();
secDb.createCollection("fraud_alerts");

// 2. Filter the Change Stream pipeline strictly to INSERT events
const pipeline = [
  {
    $match: {
      operationType: "insert"
    }
  }
];

// 3. Open the Change Stream cursor
const alertStream = secDb.fraud_alerts.watch(pipeline);

print("=== MONITORING `fraud_alerts` COLLECTION FOR NEW INSERTS ===");

// 4. Simulate incoming fraud alerts (plus an update that should be ignored by the stream)
secDb.fraud_alerts.insertOne({
  alertId: "FRD-9001",
  accountNumber: "SB-1003",
  severity: "CRITICAL",
  ruleTriggered: "RAPID_DRAIN_ATTEMPT",
  attemptedAmount: 4000.0,
  detectedAt: new Date("2026-11-23T12:05:00Z"),
  status: "OPEN"
});

// Update an existing alert (ignored because pipeline matches only `insert`)
secDb.fraud_alerts.updateOne(
  { alertId: "FRD-9001" },
  { $set: { status: "INVESTIGATING" } }
);

secDb.fraud_alerts.insertOne({
  alertId: "FRD-9002",
  accountNumber: "SB-1001",
  severity: "HIGH",
  ruleTriggered: "IMPOSSIBLE_TRAVEL_LOGIN",
  location: "London, UK -> Chennai, IN (15 mins)",
  detectedAt: new Date("2026-11-23T12:08:00Z"),
  status: "OPEN"
});

// 5. Consume & print every inserted alert from the Change Stream
let count = 0;
while (count < 2 && alertStream.hasNext()) {
  const changeEvent = alertStream.next();
  count++;

  const doc = changeEvent.fullDocument;
  print(`\n[FRAUD ALERT #${count} DETECTED]`);
  print(`  Resume Token : ${tojson(changeEvent._id)}`);
  print(`  Alert ID     : ${doc.alertId}`);
  print(`  Account      : ${doc.accountNumber}`);
  print(`  Severity     : ${doc.severity}`);
  print(`  Rule         : ${doc.ruleTriggered}`);
  print(`  Detected At  : ${doc.detectedAt.toISOString()}`);
}

alertStream.close();
print("\n=== FRAUD ALERT STREAM CLOSED CLEANLY ===");