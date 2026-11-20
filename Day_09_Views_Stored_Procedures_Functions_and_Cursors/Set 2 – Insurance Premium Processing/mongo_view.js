const dbName = "insurance_crm_db";
const insDb = db.getSiblingDB(dbName);

// 1. Reset & seed sample customer_communications collection
insDb.vw_unresolved_complaints.drop();
insDb.customer_communications.drop();

insDb.customer_communications.insertMany([
  {
    commId: "COMM-101",
    policyNumber: "POL-2026-001",
    customerName: "Karthik Raghavan",
    channel: "EMAIL",
    commType: "COMPLAINT",
    status: "OPEN",
    priority: "HIGH",
    subject: "No-Claim Bonus discount not reflected on renewal notice",
    createdAt: new Date("2026-11-12T09:30:00Z"),
    internalAgentNotes: "Sensitive adjuster note - hide from view"
  },
  {
    commId: "COMM-102",
    policyNumber: "POL-2026-002",
    customerName: "Meera Sundaram",
    channel: "PHONE",
    commType: "COMPLAINT",
    status: "ESCALATED",
    priority: "CRITICAL",
    subject: "Hospital cashless claim approval delayed beyond 48 hours",
    createdAt: new Date("2026-11-15T14:15:00Z"),
    internalAgentNotes: "Escalated to senior medical underwriter"
  },
  {
    commId: "COMM-103",
    policyNumber: "POL-2026-003",
    customerName: "Vikramaditya Nair",
    channel: "CHAT",
    commType: "COMPLAINT",
    status: "RESOLVED",
    priority: "LOW",
    subject: "Address spelling correction on policy schedule",
    createdAt: new Date("2026-11-05T11:00:00Z"),
    resolvedAt: new Date("2026-11-06T10:00:00Z")
  },
  {
    commId: "COMM-104",
    policyNumber: "POL-2026-004",
    customerName: "Ananya Iyer",
    channel: "EMAIL",
    commType: "INQUIRY",
    status: "OPEN",
    priority: "LOW",
    subject: "Requesting duplicate copy of last year's tax receipt",
    createdAt: new Date("2026-11-18T16:00:00Z")
  }
]);

// 2. Create the MongoDB View filtered strictly to unresolved complaints
insDb.createView(
  "vw_unresolved_complaints",
  "customer_communications",
  [
    {
      $match: {
        commType: "COMPLAINT",
        status: { $in: ["OPEN", "ESCALATED"] }
      }
    },
    {
      $project: {
        _id: 0,
        commId: 1,
        policyNumber: 1,
        customerName: 1,
        channel: 1,
        status: 1,
        priority: 1,
        subject: 1,
        createdAt: 1
        // internalAgentNotes is omitted from the view projection
      }
    },
    {
      $sort: { priority: 1, createdAt: 1 }
    }
  ]
);

print("=== QUERYING MONGODB VIEW: vw_unresolved_complaints ===");
printjson(insDb.vw_unresolved_complaints.find().toArray());

// 3. Demonstrate dynamic update when a new complaint arrives in base collection
insDb.customer_communications.insertOne({
  commId: "COMM-105",
  policyNumber: "POL-2026-005",
  customerName: "Karthik Raghavan",
  channel: "PORTAL",
  commType: "COMPLAINT",
  status: "OPEN",
  priority: "MEDIUM",
  subject: "Auto-debit mandate failed despite sufficient bank balance",
  createdAt: new Date()
});

print("\n=== RE-QUERYING VIEW AFTER NEW UNRESOLVED COMPLAINT (COUNT = 3) ===");
printjson(insDb.vw_unresolved_complaints.find().toArray());

// OUTPUT:

// === QUERYING MONGODB VIEW: vw_unresolved_complaints ===
// [
//   {
//     commId: 'COMM-102',
//     policyNumber: 'POL-2026-002',
//     customerName: 'Meera Sundaram',
//     channel: 'PHONE',
//     status: 'ESCALATED',
//     priority: 'CRITICAL',
//     subject: 'Hospital cashless claim approval delayed beyond 48 hours',
//     createdAt: 2026-11-15T14:15:00.000Z
//   },
//   {
//     commId: 'COMM-101',
//     policyNumber: 'POL-2026-001',
//     customerName: 'Karthik Raghavan',
//     channel: 'EMAIL',
//     status: 'OPEN',
//     priority: 'HIGH',
//     subject: 'No-Claim Bonus discount not reflected on renewal notice',
//     createdAt: 2026-11-12T09:30:00.000Z
//   }
// ]

// === RE-QUERYING VIEW AFTER NEW UNRESOLVED COMPLAINT (COUNT = 3) ===
// [
//   {
//     commId: 'COMM-102',
//     policyNumber: 'POL-2026-002',
//     customerName: 'Meera Sundaram',
//     channel: 'PHONE',
//     status: 'ESCALATED',
//     priority: 'CRITICAL',
//     subject: 'Hospital cashless claim approval delayed beyond 48 hours',
//     createdAt: 2026-11-15T14:15:00.000Z
//   },
//   {
//     commId: 'COMM-101',
//     policyNumber: 'POL-2026-001',
//     customerName: 'Karthik Raghavan',
//     channel: 'EMAIL',
//     status: 'OPEN',
//     priority: 'HIGH',
//     subject: 'No-Claim Bonus discount not reflected on renewal notice',
//     createdAt: 2026-11-12T09:30:00.000Z
//   },
//   {
//     commId: 'COMM-105',
//     policyNumber: 'POL-2026-005',
//     customerName: 'Karthik Raghavan',
//     channel: 'PORTAL',
//     status: 'OPEN',
//     priority: 'MEDIUM',
//     subject: 'Auto-debit mandate failed despite sufficient bank balance',
//     createdAt: 2026-11-20T06:13:11.668Z
//   }
// ]
// test
// Selection deleted


