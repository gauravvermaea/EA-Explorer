-- =====================================================================================
-- 0159_r19_9_sync_batch_ids: site sync's batches get an id of their own and a batch sent twice is taken once (D1294;
-- owner, 27 Dec 2026, 07:39: "each batch should have a GUID or some sort of ID, That should be checked before applying the
-- batch ... A duplicate batch should be rejected by saying already in queue or something but still placed in the DB table
-- as received with duplicate ... 1. The GUID is time ordered 2. Its has is also stored for easy comparison").
--   batch_id   the batch's own id, made by Site 1 (a UUID version 7: its first 48 bits are the time, so ids sort as they
--              were made) and kept by Site 2 as sent; empty for batches from before this
--   duplicate  a new state: a batch already here, answered and recorded, never committed; one row per number
-- The id and the SHA-256 (already kept) are indexed per pairing, so the check costs nothing however long the queue is.
-- Constraints and indexes only; no logic (D248).
-- =====================================================================================

ALTER TABLE IF EXISTS core.sync_batches ADD COLUMN IF NOT EXISTS batch_id uuid;
COMMENT ON COLUMN core.sync_batches.batch_id IS
    'D1294: the batch''s own id, time ordered (UUID v7), made by the sending site and kept by the receiving one';

ALTER TABLE IF EXISTS core.sync_batches DROP CONSTRAINT IF EXISTS sync_batches_status_check;
ALTER TABLE IF EXISTS core.sync_batches ADD CONSTRAINT sync_batches_status_check
    CHECK (status IN ('queued', 'sending', 'sent', 'failed', 'received', 'waiting', 'committing', 'committed', 'discarded',
                      'duplicate'));

-- a number is taken once; a duplicate of it is a row of its own, one per number however often it comes
DROP INDEX IF EXISTS core.sync_batches_seq;
CREATE UNIQUE INDEX IF NOT EXISTS sync_batches_seq ON core.sync_batches (pairing_id, direction, seq)
    WHERE status <> 'duplicate';
CREATE UNIQUE INDEX IF NOT EXISTS sync_batches_seq_duplicate ON core.sync_batches (pairing_id, direction, seq)
    WHERE status = 'duplicate';

CREATE INDEX IF NOT EXISTS sync_batches_batch_id ON core.sync_batches (pairing_id, direction, batch_id)
    WHERE batch_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS sync_batches_sha256 ON core.sync_batches (pairing_id, direction, sha256);
-- the 10-minute clean-up: the batches done with, by when
CREATE INDEX IF NOT EXISTS sync_batches_done ON core.sync_batches (status, committed_at)
    WHERE status IN ('committed', 'discarded', 'duplicate');
