-- Naive: walks the tree properly, but decides which parents are missing one list at a time and stacks the results. A parent absent from one hierarchical list but present in the other gets a placeholder row next to its real row, so the table has too many rows and some branches end on the wrong root.
WITH RECURSIVE from_ventures AS (
    SELECT DISTINCT TagID, Label, ParentTagID, 'listed' AS origin FROM venture_tags
    UNION ALL
    SELECT DISTINCT ParentTagID, NULL, NULL, 'placeholder'
    FROM venture_tags
    WHERE ParentTagID IS NOT NULL AND ParentTagID NOT IN (SELECT TagID FROM venture_tags)
),
from_loans_fa AS (
    SELECT DISTINCT TagID, Label, ParentTagID, 'listed' AS origin FROM loan_topics
    UNION ALL
    SELECT DISTINCT ParentTagID, NULL, NULL, 'placeholder'
    FROM loan_topics
    WHERE ParentTagID IS NOT NULL AND ParentTagID NOT IN (SELECT TagID FROM loan_topics)
),
dim AS (
    SELECT * FROM from_ventures
    UNION
    SELECT * FROM from_loans_fa
    UNION
    SELECT DISTINCT TagID, Label, CAST(NULL AS BIGINT), 'listed' FROM loan_tags
),
walk AS (
    SELECT TagID, Label, ParentTagID, origin, TagID AS at_tag, ParentTagID AS next_up, 0 AS depth
    FROM dim
    UNION ALL
    SELECT w.TagID, w.Label, w.ParentTagID, w.origin, d.TagID, d.ParentTagID, w.depth + 1
    FROM walk w
    JOIN dim d ON d.TagID = w.next_up
)
SELECT DISTINCT TagID, Label, ParentTagID, at_tag AS RootTagID, depth, origin
FROM walk
WHERE next_up IS NULL
ORDER BY TagID;
