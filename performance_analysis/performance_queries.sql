
USE movie_rating_system;

-- ==========================================
-- 1. BASELINE QUERY
-- Analyse average movie ratings before
-- adding the composite index.
-- ==========================================

EXPLAIN ANALYZE
SELECT
    m.movie_id,
    m.title,
    AVG(r.rating_value) AS average_rating,
    COUNT(r.user_id) AS total_ratings
FROM MOVIE m
LEFT JOIN RATES r
    ON m.movie_id = r.movie_id
GROUP BY
    m.movie_id,
    m.title
ORDER BY
    average_rating DESC;


-- ==========================================
-- 2. CREATE COMPOSITE INDEX
-- The index supports lookups by movie_id
-- and provides rating_value in the index.
-- ==========================================

CREATE INDEX idx_rates_movie_rating
ON RATES (movie_id, rating_value);


-- ==========================================
-- 3. OPTIMIZED QUERY
-- Run the same query again to compare
-- the execution plan after indexing.
-- ==========================================

EXPLAIN ANALYZE
SELECT
    m.movie_id,
    m.title,
    AVG(r.rating_value) AS average_rating,
    COUNT(r.user_id) AS total_ratings
FROM MOVIE m
LEFT JOIN RATES r
    ON m.movie_id = r.movie_id
GROUP BY
    m.movie_id,
    m.title
ORDER BY
    average_rating DESC;
