CREATE TABLE dm_reviews_attachments
(
    has_photo     Bool,
    has_video     Bool,
    reviews_count Int64,
    ratings_sum   Float64,
    like_count    Int64,
    dislike_count Int64
) ENGINE = SummingMergeTree()
      ORDER BY (has_photo, has_video);

CREATE MATERIALIZED VIEW mv_reviews_to_attachments TO dm_reviews_attachments AS
SELECT JSONHas(attachments, 'photos') AS has_photo,
       JSONHas(attachments, 'videos') AS has_video,
       sum(sign)                 AS reviews_count,
       sum(sign * star)          AS ratings_sum,
       sum(sign * like_count)    AS like_count,
       sum(sign * dislike_count) AS dislike_count
FROM fact_reviews
GROUP BY has_photo, has_video;
