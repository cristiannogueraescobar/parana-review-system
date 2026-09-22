-- QHO442 AE2 - Parana Review System
-- Recreate the three review tables with named CHECK constraints.
-- SQLite does not support ALTER TABLE ADD CONSTRAINT, so the tables are
-- dropped and recreated. The existing Parana tables are NOT modified.
-- Run order: 02_create -> 03_populate -> 04_integrity_tests

PRAGMA foreign_keys = ON;

-- Child tables are dropped first because of the foreign key dependencies
DROP TABLE IF EXISTS product_reviews;
DROP TABLE IF EXISTS seller_reviews;
DROP TABLE IF EXISTS review_ratings;

-- ----------------------------------------------------------------
-- review_ratings: lookup table holding the five star rating levels
-- ----------------------------------------------------------------
CREATE TABLE review_ratings (
    rating_id INTEGER NOT NULL,
    star_rating TEXT NOT NULL,
    rating_description TEXT NOT NULL,
    CONSTRAINT review_ratings_pk
        PRIMARY KEY (rating_id),
    CONSTRAINT review_ratings_star_rating_uq
        UNIQUE (star_rating),
    CONSTRAINT review_ratings_rating_description_uq
        UNIQUE (rating_description),
    CONSTRAINT review_ratings_rating_id_check
        CHECK (rating_id BETWEEN 1 AND 5)
);

-- ----------------------------------------------------------------
-- product_reviews: reviews written by a shopper about a product
-- ----------------------------------------------------------------
CREATE TABLE product_reviews (
    product_review_id INTEGER CONSTRAINT product_reviews_pk PRIMARY KEY AUTOINCREMENT,
    shopper_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    rating_id INTEGER NOT NULL,
    review_comment TEXT NOT NULL,
    review_date_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT product_reviews_shoppers_fk FOREIGN KEY (shopper_id)
        REFERENCES shoppers(shopper_id),
    CONSTRAINT product_reviews_products_fk FOREIGN KEY (product_id)
        REFERENCES products(product_id),
    CONSTRAINT product_reviews_review_ratings_fk FOREIGN KEY (rating_id)
        REFERENCES review_ratings(rating_id),
    CONSTRAINT product_reviews_review_comment_check
        CHECK (LENGTH(TRIM(review_comment)) > 0)
);

-- ----------------------------------------------------------------
-- seller_reviews: reviews written by a shopper about a seller
-- ----------------------------------------------------------------
CREATE TABLE seller_reviews (
    seller_review_id INTEGER CONSTRAINT seller_reviews_pk PRIMARY KEY AUTOINCREMENT,
    shopper_id INTEGER NOT NULL,
    seller_id INTEGER NOT NULL,
    rating_id INTEGER NOT NULL,
    review_comment TEXT NOT NULL,
    review_date_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT seller_reviews_shoppers_fk FOREIGN KEY (shopper_id)
        REFERENCES shoppers(shopper_id),
    CONSTRAINT seller_reviews_sellers_fk FOREIGN KEY (seller_id)
        REFERENCES sellers(seller_id),
    CONSTRAINT seller_reviews_review_ratings_fk FOREIGN KEY (rating_id)
        REFERENCES review_ratings(rating_id),
    CONSTRAINT seller_reviews_review_comment_check
        CHECK (LENGTH(TRIM(review_comment)) > 0)
);