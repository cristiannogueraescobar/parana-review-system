-- QHO442 AE2 - Parana Review System
-- Populate the three review tables with test data.

INSERT INTO review_ratings (rating_id, star_rating, rating_description) VALUES
(1, '*',     'Poor'),
(2, '**',    'Fair'),
(3, '***',   'Good'),
(4, '****',  'Very Good'),
(5, '*****', 'Excellent');

INSERT INTO product_reviews (product_review_id, shopper_id, product_id, rating_id, review_comment, review_date_time) VALUES
(1, 10000, 3000000, 5, 'Excellent picture quality and easy to set up.',   '2026-07-06 13:55:03'),
(2, 10001, 3000000, 4, 'Good TV overall, but the sound could be better.', '2026-07-06 13:55:03'),
(3, 10003, 3007759, 3, 'The laptop works fine for basic tasks.',          '2026-07-06 13:55:03'),
(4, 10004, 3000021, 2, 'The product was not as good as expected.',        '2026-07-06 13:55:03'),
(5, 10005, 3007903, 1, 'The console had issues after setup.',             '2026-07-06 13:55:03'),
(6, 10006, 3007759, 5, 'Very good laptop for the price.',                 '2026-07-06 13:55:03'),
(7, 10008, 3007903, 4, 'Good performance and easy to use.',               '2026-07-06 13:55:03'),
(8, 10010, 3000000, 3, 'Average product, acceptable but not excellent.',  '2026-07-06 13:55:03'),
(9, 10011, 3000021, 4, 'Testing default date and time value.',            '2026-07-06 15:38:35');

INSERT INTO seller_reviews (seller_review_id, shopper_id, seller_id, rating_id, review_comment, review_date_time) VALUES
(1, 10000, 200000, 5, 'Excellent customer service and fast delivery.',       '2026-07-06 14:03:48'),
(2, 10001, 200001, 4, 'Good communication and the order arrived on time.',   '2026-07-06 14:03:48'),
(3, 10003, 200002, 3, 'The service was acceptable but not outstanding.',     '2026-07-06 14:03:48'),
(4, 10004, 200003, 2, 'Delivery was slower than expected.',                  '2026-07-06 14:03:48'),
(5, 10005, 200004, 1, 'Poor communication and delayed delivery.',            '2026-07-06 14:03:48'),
(6, 10006, 200005, 5, 'Very professional seller and highly recommended.',    '2026-07-06 14:03:48'),
(7, 10008, 200006, 4, 'Good experience and quick response from the seller.', '2026-07-06 14:03:48'),
(8, 10010, 200007, 3, 'Average service, but the order arrived safely.',      '2026-07-06 14:03:48');

-- Additional test data to prove the functional requirements:
-- one shopper (10000) submitting multiple product and seller reviews,
-- and one seller (200000) receiving multiple reviews.
-- IDs and dates are omitted so AUTOINCREMENT and DEFAULT CURRENT_TIMESTAMP are used.

INSERT INTO product_reviews (shopper_id, product_id, rating_id, review_comment) VALUES
(10000, 3007759, 4, 'Fast laptop with a good screen for the price.'),
(10000, 3007903, 2, 'The console is noisy when playing for long periods.');

INSERT INTO seller_reviews (shopper_id, seller_id, rating_id, review_comment) VALUES
(10000, 200001, 4, 'Well packaged and delivered earlier than expected.'),
(10001, 200000, 3, 'Delivery was fine but tracking updates were slow.'),
(10003, 200000, 5, 'Very helpful when I needed to change my order.');