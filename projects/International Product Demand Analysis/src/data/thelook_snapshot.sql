-- Fixed positive completed-purchase snapshot; parameters are UTC timestamps.
SELECT i.id AS source_line_id, CAST(o.order_id AS STRING) AS order_id,
       CAST(o.user_id AS STRING) AS customer_id,
       CAST(i.product_id AS STRING) AS product_id,
       p.name AS product_name, u.country,
       o.created_at AS order_datetime, 1.0 AS quantity,
       CAST(i.sale_price AS FLOAT64) AS unit_price,
       o.num_of_item AS expected_order_items
FROM `bigquery-public-data.thelook_ecommerce.orders` AS o
JOIN `bigquery-public-data.thelook_ecommerce.order_items` AS i
  ON o.order_id = i.order_id AND o.user_id = i.user_id
JOIN `bigquery-public-data.thelook_ecommerce.users` AS u ON u.id = o.user_id
JOIN `bigquery-public-data.thelook_ecommerce.products` AS p ON p.id = i.product_id
WHERE o.created_at >= @start AND o.created_at < @end
  AND o.status = 'Complete' AND i.status = 'Complete'
  AND i.sale_price > 0
  AND u.country IS NOT NULL AND TRIM(u.country) != ''
  AND NOT EXISTS (
    SELECT 1 FROM `bigquery-public-data.thelook_ecommerce.order_items` AS check_item
    WHERE check_item.order_id = o.order_id
      AND (check_item.status != 'Complete' OR check_item.status IS NULL
           OR check_item.sale_price <= 0 OR check_item.sale_price IS NULL)
  )
ORDER BY o.order_id, i.id
