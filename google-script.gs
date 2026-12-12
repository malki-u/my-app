/**
 * "הכלים שלי" – סקריפט גוגל
 * רץ בחשבון הגוגל שלך, בחינם, כל 30 דקות:
 *  1. מתייק חשבוניות וקבלות חדשות לתוויות ב-Gmail
 *  2. מוחק (לאשפה) פרסומות של AliExpress ו-Temu
 *  3. מעביר לאפליקציה את רשימת הקבלות
 * את הקוד הזה מדביקים פעם אחת ב-script.google.com
 */

// כללי התיוק. הסדר חשוב: מהספציפי לכללי
const RULES = [
  ['from:(notify@morning.co OR notifications@greeninvoice.co.il) subject:"מלכי עובד"', 'חשבוניות/Morning'],
  ['from:(ituran.com OR ituran.info) subject:חשבונית', 'חשבוניות/איתוראן'],
  ['from:amisragas.co.il', 'חשבוניות/אמישראגז'],
  ['from:salemgaz.co.il', 'חשבוניות/סלם גז'],
  ['from:magicnet.co.il', 'חשבוניות/Magicnet'],
  ['from:stingtv.co.il subject:חשבונית', 'חשבוניות/STING'],
  ['from:aliexpress -category:promotions (order OR payment OR receipt OR הזמנה OR תשלום OR shipped)', 'חשבוניות/AliExpress'],
  ['from:(booking.com OR lastminute.co.il OR fattal.co.il OR gett.com OR shlomo.co.il OR brownhotels.com OR stripe.com) (invoice OR receipt OR קבלה OR חשבונית OR נסיעת)', 'חשבוניות/נסיעות ומלונות'],
  ['(from:kidum-edu.org.il OR (from:yuni.co.il subject:"קבלה ל"))', 'קבלות/שכר לימוד'],
  ['subject:(קבלה OR "אישור תשלום" OR receipt) -subject:(בחינת OR בחינות OR ועדת OR ועדות OR זימון) has:nouserlabels', 'קבלות'],
  ['subject:(חשבונית OR "חשבון עסקה" OR invoice) -subject:(רפורמת OR "חשבונית ירוקה") has:nouserlabels', 'חשבוניות/אחר'],
];

const SHOW_LABELS = ['חשבוניות/Morning','קבלות','חשבוניות/איתוראן','חשבוניות/אמישראגז','חשבוניות/סלם גז','חשבוניות/Magicnet','חשבוניות/STING','חשבוניות/נסיעות ומלונות','קבלות/שכר לימוד','חשבוניות/AliExpress','חשבוניות/אחר'];

function label_(name) {
  return GmailApp.getUserLabelByName(name) || GmailApp.createLabel(name);
}

// מתייק מיילים מהיומיים האחרונים
function fileEmails() {
  RULES.forEach(([q, name]) => {
    const lb = label_(name);
    const threads = GmailApp.search(q + ' newer_than:2d -label:"' + name + '"', 0, 100);
    if (threads.length) lb.addToThreads(threads);
  });
}

// מעביר לאשפה פרסומות של AliExpress ו-Temu (נשאר באשפה 30 יום)
function cleanPromos() {
  const threads = GmailApp.search('(from:aliexpress OR from:temu) category:promotions newer_than:7d', 0, 100);
  if (threads.length) GmailApp.moveThreadsToTrash(threads);
}

function run() {
  fileEmails();
  cleanPromos();
}

// מריצים פעם אחת: מפעיל את הריצה האוטומטית כל 30 דקות
function setup() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('run').timeBased().everyMinutes(30).create();
  run();
}

// האפליקציה פונה לכאן כדי לקבל את רשימת הקבלות
function doGet() {
  const out = [];
  SHOW_LABELS.forEach(name => {
    const lb = GmailApp.getUserLabelByName(name);
    if (!lb) return;
    lb.getThreads(0, 30).forEach(t => {
      const m = t.getMessages()[0];
      const from = m.getFrom().replace(/<.*>/, '').replace(/"/g, '').trim();
      out.push({
        id: t.getId(),
        label: name,
        from: from,
        subject: t.getFirstMessageSubject(),
        date: t.getLastMessageDate().toISOString(),
        unread: t.isUnread()
      });
    });
  });
  out.sort((a, b) => b.date.localeCompare(a.date));
  return ContentService.createTextOutput(JSON.stringify({updated: new Date().toISOString(), items: out.slice(0, 300)}))
    .setMimeType(ContentService.MimeType.JSON);
}
