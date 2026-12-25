-- ordered
-- Trap 1 (closure): a parent link must point at a row, and some parent IDs are never listed as a tag anywhere, so the table needs placeholder rows for them; without those rows the table is short and the branches have nowhere to end. Trap 2 (pooling): which parents are missing can only be decided after pooling the lists, because a parent absent from one hierarchical list is sometimes present in the other; deciding list by list invents placeholders for tags that exist.
WITH RECURSIVE listed AS (
    -- one row per tag ID, pooled over the three lists (UNION removes the repeats)
    SELECT TagID, Label, ParentTagID FROM venture_tags
    UNION
    SELECT TagID, Label, ParentTagID FROM loan_topics
    UNION
    SELECT TagID, Label, CAST(NULL AS BIGINT) FROM loan_tags
),
placeholders AS (
    SELECT DISTINCT l.ParentTagID AS TagID
    FROM listed l
    WHERE l.ParentTagID IS NOT NULL
      AND NOT EXISTS (SELECT 1 FROM listed x WHERE x.TagID = l.ParentTagID)
),
dim AS (
    SELECT TagID, Label, ParentTagID, 'listed' AS origin FROM listed
    UNION ALL
    SELECT TagID, NULL, NULL, 'placeholder' FROM placeholders
),
walk AS (
    SELECT TagID, TagID AS at_tag, ParentTagID AS next_up, 0 AS depth
    FROM dim
    UNION ALL
    SELECT w.TagID, d.TagID, d.ParentTagID, w.depth + 1
    FROM walk w
    JOIN dim d ON d.TagID = w.next_up
),
roots AS (
    SELECT TagID, at_tag AS RootTagID, depth
    FROM walk
    WHERE next_up IS NULL
)
SELECT d.TagID, d.Label, d.ParentTagID, r.RootTagID, r.depth, d.origin
FROM dim d
JOIN roots r USING (TagID)
ORDER BY d.TagID;
