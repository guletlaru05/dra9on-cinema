-- Only the Worker writes. Inspect submissions in the restricted D1 admin console.
CREATE TABLE IF NOT EXISTS lecture_inquiries (
  id TEXT PRIMARY KEY NOT NULL,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  organization TEXT NOT NULL,
  attendees INTEGER,
  schedule TEXT NOT NULL,
  duration TEXT NOT NULL,
  topic TEXT NOT NULL,
  consent INTEGER NOT NULL CHECK(consent=1),
  mail_status TEXT NOT NULL DEFAULT 'pending' CHECK(mail_status IN ('pending','sent','failed'))
);
CREATE INDEX IF NOT EXISTS lecture_expiry ON lecture_inquiries(expires_at);
