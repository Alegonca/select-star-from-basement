-- ordered
-- Trap 1: the tags under a missing parent include children of children; only a recursive walk finds them all. Trap 2: the tag list repeats every tag once per venture, and a venture often carries several tags from the same branch, so both tags and ventures (and their money) must be counted once.
WITH RECURSIVE tags AS (
    -- one row per tag
    SELECT DISTINCT TagID, ParentTagID
    FROM venture_tags
),
tree AS (
    -- start: tags whose parent is referenced but never appears as a tag itself
    SELECT t.ParentTagID AS missing_parent, t.TagID, 1 AS depth
    FROM tags t
    WHERE t.ParentTagID IS NOT NULL
      AND t.ParentTagID NOT IN (SELECT TagID FROM tags)
    UNION ALL
    SELECT tree.missing_parent, t.TagID, tree.depth + 1
    FROM tree
    JOIN tags t ON t.ParentTagID = tree.TagID
),
branch_ventures AS (
    SELECT DISTINCT tree.missing_parent, pt.VentureID
    FROM tree
    JOIN venture_tags pt USING (TagID)
),
branch_money AS (
    SELECT bp.missing_parent, count(*) AS ventures, sum(p.HouseMoney) AS house_total
    FROM branch_ventures bp
    JOIN ventures p USING (VentureID)
    GROUP BY bp.missing_parent
),
branch_tags AS (
    SELECT missing_parent, count(*) FILTER (WHERE depth = 1) AS children, count(*) AS descendants
    FROM tree
    GROUP BY missing_parent
)
SELECT bt.missing_parent, bt.children, bt.descendants, bm.ventures, bm.house_total
FROM branch_tags bt
JOIN branch_money bm USING (missing_parent)
ORDER BY bm.ventures DESC, bt.missing_parent;
