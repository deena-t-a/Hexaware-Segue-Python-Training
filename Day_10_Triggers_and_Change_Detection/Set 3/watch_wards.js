const dbName = "hospital_ops_db";
const hospDb = db.getSiblingDB(dbName);

// 1. Clean slate
hospDb.ward_alerts.drop();
hospDb.createCollection("ward_alerts");

// 2. Aggregation pipeline matching ONLY new INSERTs where severity === 'critical'
const pipeline = [
  {
    $match: {
      operationType: "insert",
      "fullDocument.severity": "critical"
    }
  }
];

// 3. Open the Change Stream cursor
const wardAlertStream = hospDb.ward_alerts.watch(pipeline);

print("=== MONITORING `ward_alerts` FOR NEW CRITICAL ALERTS ===");

// 4. Simulate incoming alerts (2 critical alerts + 1 warning alert ignored by stream)
hospDb.ward_alerts.insertOne({
  alertId: "WRD-501",
  wardId: 20,
  wardName: "ICU-North",
  severity: "critical",
  message: "ICU-North reached 100% capacity (5/5 beds occupied).",
  alertTime: new Date("2026-11-23T12:10:00Z")
});

// Non-critical alert (filtered out by pipeline)
hospDb.ward_alerts.insertOne({
  alertId: "WRD-502",
  wardId: 30,
  wardName: "Pediatrics-West",
  severity: "warning",
  message: "Pediatrics-West reached 80% occupancy (8/10 beds).",
  alertTime: new Date("2026-11-23T12:12:00Z")
});

hospDb.ward_alerts.insertOne({
  alertId: "WRD-503",
  wardId: 10,
  wardName: "General-East",
  severity: "critical",
  message: "Emergency surge: isolation wing at full capacity.",
  alertTime: new Date("2026-11-23T12:15:00Z")
});

// 5. Consume & print the ward and time for every critical alert
let criticalCount = 0;
while (criticalCount < 2 && wardAlertStream.hasNext()) {
  const event = wardAlertStream.next();
  criticalCount++;

  const alertDoc = event.fullDocument;
  print(`\n[CRITICAL WARD ALERT #${criticalCount}]`);
  print(`  Ward       : ${alertDoc.wardName} (WardID: ${alertDoc.wardId})`);
  print(`  Alert Time : ${alertDoc.alertTime.toISOString()}`);
  print(`  Details    : ${alertDoc.message}`);
}

wardAlertStream.close();
print("\n=== WARD ALERT CHANGE STREAM CLOSED CLEANLY ===");