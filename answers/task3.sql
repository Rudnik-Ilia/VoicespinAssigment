CREATE TABLE calls (
    id INTEGER PRIMARY KEY,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE call_events (
    id INTEGER PRIMARY KEY,
    call_id INTEGER NOT NULL REFERENCES calls(id),
    event_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO calls (id, status) VALUES
    (101, 'COMPLETED'),
    (102, 'COMPLETED'),
    (103, 'CREATED');

INSERT INTO call_events (id, call_id, event_id, event_type) VALUES
    (501, 101, 'ev-7', 'CALL_COMPLETED'),
    (502, 101, 'ev-7', 'CALL_COMPLETED'),
    (503, 103, 'ev-9', 'CALL_STARTED');

SELECT call_id, event_id, COUNT(*) AS copies
FROM call_events
GROUP BY call_id, event_id
HAVING COUNT(*) > 1
ORDER BY call_id, event_id;

SELECT c.id
FROM calls AS c
WHERE c.status = 'COMPLETED'
  AND NOT EXISTS (
      SELECT 1
      FROM call_events AS e
      WHERE e.call_id = c.id
        AND e.event_type = 'CALL_COMPLETED'
  )
ORDER BY c.id;
