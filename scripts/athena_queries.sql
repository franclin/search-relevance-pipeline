-- Example Athena/Trino queries for search quality analysis

-- 1. Daily average metrics
SELECT 
    date,
    AVG("precision@5") AS avg_precision_5,
    AVG(recall_10) AS avg_recall_10,
    AVG(ndcg_10) AS avg_ndcg_10,
    COUNT(*) AS total_queries
FROM search_quality_db.search_metrics
WHERE date >= '2025-05-01'
GROUP BY date
ORDER BY date DESC;

-- 2. Top 10 worst performing queries (lowest recall)
SELECT 
    query_text,
    AVG(recall_10) AS avg_recall,
    COUNT(*) AS sample_size
FROM search_quality_db.search_metrics
GROUP BY query_text
ORDER BY avg_recall ASC
LIMIT 10;

-- 3. Queries that need improvement (low precision but high volume)
SELECT 
    query_text,
    AVG("precision@5") AS avg_precision,
    AVG(recall_10) AS avg_recall,
    COUNT(*) AS frequency
FROM search_quality_db.search_metrics
GROUP BY query_text
HAVING AVG("precision@5") < 0.5
ORDER BY frequency DESC
LIMIT 20;

-- 4. Hourly trend analysis
SELECT 
    date,
    EXTRACT(HOUR FROM FROM_ISO8601_TIMESTAMP(timestamp)) AS hour,
    AVG(ndcg_10) AS avg_ndcg
FROM search_quality_db.search_metrics
WHERE date = CURRENT_DATE
GROUP BY date, EXTRACT(HOUR FROM FROM_ISO8601_TIMESTAMP(timestamp))
ORDER BY hour;

-- 5. Comparison between query categories (if you add category field)
-- SELECT 
--     query_category,
--     AVG("precision@5") AS avg_precision,
--     AVG(recall_10) AS avg_recall
-- FROM search_quality_db.search_metrics
-- GROUP BY query_category;