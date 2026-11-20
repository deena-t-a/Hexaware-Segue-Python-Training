const dbName = "telecom_notifications_db";
const telDb = db.getSiblingDB(dbName);

// 1. Clean slate & seed sample notification_log documents
telDb.vw_unread_notifications_per_subscriber.drop();
telDb.notification_log.drop();

telDb.notification_log.insertMany([
  { subscriberId: 1001, msisdn: "9840010001", type: "LOW_BALANCE", message: "Balance is 18.50", isRead: false, sentAt: new Date("2026-11-18T08:00:00Z") },
  { subscriberId: 1001, msisdn: "9840010001", type: "VALIDITY_EXPIRY", message: "Plan expires in 5 days", isRead: false, sentAt: new Date("2026-11-19T09:00:00Z") },
  { subscriberId: 1001, msisdn: "9840010001", type: "PROMO_OFFER", message: "Get 2GB extra on 199", isRead: true,  sentAt: new Date("2026-11-15T10:00:00Z") },

  { subscriberId: 1003, msisdn: "9840010003", type: "LOW_BALANCE", message: "Balance is 42.00", isRead: false, sentAt: new Date("2026-11-19T11:30:00Z") },
  { subscriberId: 1003, msisdn: "9840010003", type: "LOW_BALANCE", message: "Reminder: Recharge now", isRead: false, sentAt: new Date("2026-11-20T07:00:00Z") },
  { subscriberId: 1003, msisdn: "9840010003", type: "VALIDITY_EXPIRY", message: "2 days left", isRead: false, sentAt: new Date("2026-11-20T07:30:00Z") },

  { subscriberId: 1002, msisdn: "9840010002", type: "RECHARGE_SUCCESS", message: "199 plan active", isRead: true, sentAt: new Date("2026-11-18T14:00:00Z") }
]);

// 2. Create the MongoDB View via db.createView()
telDb.createView(
  "vw_unread_notifications_per_subscriber",
  "notification_log",
  [
    {
      $match: { isRead: false }
    },
    {
      $group: {
        _id: {
          subscriberId: "$subscriberId",
          msisdn: "$msisdn"
        },
        unreadCount: { $sum: 1 },
        latestUnreadAt: { $max: "$sentAt" },
        alertTypes: { $addToSet: "$type" }
      }
    },
    {
      $project: {
        _id: 0,
        subscriberId: "$_id.subscriberId",
        msisdn: "$_id.msisdn",
        unreadCount: 1,
        latestUnreadAt: 1,
        alertTypes: 1
      }
    },
    {
      $sort: { unreadCount: -1, subscriberId: 1 }
    }
  ]
);

print("=== QUERYING MONGODB VIEW: vw_unread_notifications_per_subscriber ===");
printjson(telDb.vw_unread_notifications_per_subscriber.find().toArray());

// 3. Simulate a subscriber reading one notification and re-query the view
telDb.notification_log.updateOne(
  { subscriberId: 1003, type: "VALIDITY_EXPIRY", isRead: false },
  { $set: { isRead: true, readAt: new Date() } }
);

print("\n=== AFTER SUBSCRIBER 1003 READS 1 ALERT (UNREAD COUNT DROPS 3 -> 2) ===");
printjson(telDb.vw_unread_notifications_per_subscriber.find({ subscriberId: 1003 }).toArray());

// OUTPUT:

// === QUERYING MONGODB VIEW: vw_unread_notifications_per_subscriber ===
// [
//   {
//     unreadCount: 3,
//     latestUnreadAt: 2026-11-20T07:30:00.000Z,
//     alertTypes: [ 'VALIDITY_EXPIRY', 'LOW_BALANCE' ],
//     subscriberId: 1003,
//     msisdn: '9840010003'
//   },
//   {
//     unreadCount: 2,
//     latestUnreadAt: 2026-11-19T09:00:00.000Z,
//     alertTypes: [ 'LOW_BALANCE', 'VALIDITY_EXPIRY' ],
//     subscriberId: 1001,
//     msisdn: '9840010001'
//   }
// ]

// === AFTER SUBSCRIBER 1003 READS 1 ALERT (UNREAD COUNT DROPS 3 -> 2) ===
// [
//   {
//     unreadCount: 2,
//     latestUnreadAt: 2026-11-20T07:00:00.000Z,
//     alertTypes: [ 'LOW_BALANCE' ],
//     subscriberId: 1003,
//     msisdn: '9840010003'
//   }
// ]


