# Query Performance Analysis

## 1. Objective

The objective of this analysis was to evaluate and improve the performance of an analytical query that calculates the average rating and total number of ratings for each movie.

The query joins the `MOVIE` and `RATES` tables, groups the results by movie, and orders movies by their average rating.

## 2. Baseline Query

The original query was executed using `EXPLAIN ANALYZE` to examine its execution plan and runtime.

The baseline execution plan showed:

- A nested-loop left join between `MOVIE` and `RATES`.
- An index lookup on `RATES` using `movie_id`.
- 1,682 loops during the join operation.
- A temporary table for aggregation.
- Sorting of the results by average rating.

Three execution-time measurements were collected:

- Run 1: 119 ms
- Run 2: 149 ms
- Run 3: 153 ms

The average baseline execution time was **140.33 ms**.

## 3. Optimization

A composite index was created on the `RATES` table:

```sql
CREATE INDEX idx_rates_movie_rating
ON RATES (movie_id, rating_value);
```

The index was introduced to support lookups using `movie_id` while also including `rating_value` in the index.

This allows MySQL to use a covering index lookup when retrieving the rating information required by the query, reducing the need to access the underlying table for those values.

## 4. Optimized Query

The same analytical query was executed again using `EXPLAIN ANALYZE` after creating the composite index.

The updated execution plan showed:

- The nested-loop left join was retained.
- The join still performed 1,682 loops.
- MySQL used a **covering index lookup on `RATES` using `idx_rates_movie_rating`**.
- Aggregation and sorting were still required.

The estimated join cost decreased from approximately **40,455** before indexing to approximately **13,994** after indexing.

Three execution-time measurements were collected:

- Run 1: 114 ms
- Run 2: 97.4 ms
- Run 3: 95.6 ms

The average optimized execution time was **102.33 ms**.

## 5. Performance Comparison

| Metric | Before Indexing | After Indexing |
|---|---:|---:|
| Run 1 execution time | 119 ms | 114 ms |
| Run 2 execution time | 149 ms | 97.4 ms |
| Run 3 execution time | 153 ms | 95.6 ms |
| Average execution time | 140.33 ms | 102.33 ms |
| Join strategy | Nested-loop left join | Nested-loop left join |
| Index access | Index lookup using `movie_id` | Covering index lookup using `idx_rates_movie_rating` |
| Number of join loops | 1,682 | 1,682 |
| Estimated join cost | Approximately 40,455 | Approximately 13,994 |

The average execution time decreased from **140.33 ms to 102.33 ms**, representing an approximately **27.1% reduction**.

## 6. Findings

The composite index improved the query's access to rating information by allowing MySQL to use a covering index lookup.

The comparison demonstrated the following:

- The join strategy remained a nested-loop left join.
- The number of join loops remained unchanged at 1,682.
- The index access method changed to a covering index lookup.
- The estimated join cost decreased substantially.
- The average measured execution time decreased by approximately 27.1%.

Although the index improved data access, aggregation and sorting were still necessary to calculate and rank the average movie ratings.

## 7. Conclusion

This optimization demonstrates the importance of database indexing when working with analytical queries.

By comparing execution plans and measuring execution times before and after indexing, the project demonstrates how a suitable composite index can improve query performance.

The optimized query achieved an approximately 27.1% reduction in average execution time, showing the impact of choosing an appropriate index for the query's access pattern.
