-- Query SQL Dashboard Sakila
-- Berasal dari pages/1_Sakila.py
-- Parameter :store dan :kategori digunakan oleh aplikasi untuk filter.

-- Filter store dan kategori
SELECT store_id FROM store ORDER BY 1;
SELECT name FROM category ORDER BY 1;

-- KPI: pendapatan, jumlah penyewaan, jumlah pelanggan
SELECT SUM(p.amount) AS pendapatan,
       COUNT(DISTINCT p.rental_id) AS jumlah_sewa,
       COUNT(DISTINCT p.customer_id) AS jumlah_pelanggan
FROM payment p
JOIN rental r ON p.rental_id = r.rental_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
WHERE i.store_id IN (:store) AND c.name IN (:kategori);

-- Tren pendapatan bulanan
SELECT DATE_FORMAT(p.payment_date, '%Y-%m') AS bulan,
       SUM(p.amount) AS pendapatan
FROM payment p
JOIN rental r ON p.rental_id = r.rental_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
WHERE i.store_id IN (:store) AND c.name IN (:kategori)
GROUP BY bulan ORDER BY bulan;

-- Pendapatan per kategori
SELECT c.name AS kategori, SUM(p.amount) AS pendapatan
FROM payment p
JOIN rental r ON p.rental_id = r.rental_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
WHERE i.store_id IN (:store) AND c.name IN (:kategori)
GROUP BY c.name ORDER BY pendapatan DESC;

-- 10 film dengan pendapatan tertinggi
SELECT f.title AS film, SUM(p.amount) AS pendapatan
FROM payment p
JOIN rental r ON p.rental_id = r.rental_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
WHERE i.store_id IN (:store) AND c.name IN (:kategori)
GROUP BY f.title ORDER BY pendapatan DESC LIMIT 10;

-- 10 negara dengan pendapatan terbesar
SELECT co.country AS negara, SUM(p.amount) AS pendapatan
FROM payment p
JOIN rental r ON p.rental_id = r.rental_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
JOIN customer cu ON p.customer_id = cu.customer_id
JOIN address a ON cu.address_id = a.address_id
JOIN city ci ON a.city_id = ci.city_id
JOIN country co ON ci.country_id = co.country_id
WHERE i.store_id IN (:store) AND c.name IN (:kategori)
GROUP BY co.country ORDER BY pendapatan DESC LIMIT 10;

-- Top 10 pelanggan berdasarkan total belanja
SELECT CONCAT(cu.first_name, ' ', cu.last_name) AS pelanggan,
       COUNT(DISTINCT p.rental_id) AS jumlah_sewa,
       SUM(p.amount) AS total_belanja
FROM payment p
JOIN rental r ON p.rental_id = r.rental_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
JOIN customer cu ON p.customer_id = cu.customer_id
WHERE i.store_id IN (:store) AND c.name IN (:kategori)
GROUP BY cu.customer_id, cu.first_name, cu.last_name
ORDER BY total_belanja DESC LIMIT 10;

-- Rata-rata durasi penyewaan per kategori (hari)
SELECT c.name AS kategori,
       AVG(TIMESTAMPDIFF(HOUR, r.rental_date, r.return_date)) / 24 AS hari
FROM rental r
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
WHERE i.store_id IN (:store) AND c.name IN (:kategori)
  AND r.return_date IS NOT NULL
GROUP BY c.name ORDER BY hari DESC;

-- Keterlambatan pengembalian per kategori
SELECT c.name AS kategori,
       COUNT(*) AS total_sewa,
       SUM(CASE WHEN lama > f.rental_duration THEN 1 ELSE 0 END) AS jumlah_telat,
       ROUND(100 * SUM(CASE WHEN lama > f.rental_duration THEN 1 ELSE 0 END) / COUNT(*), 1) AS persen_telat,
       ROUND(AVG(CASE WHEN lama > f.rental_duration THEN lama - f.rental_duration END), 1) AS rata_hari_telat
FROM (
    SELECT r.rental_id, r.inventory_id,
           TIMESTAMPDIFF(HOUR, r.rental_date, r.return_date) / 24 AS lama
    FROM rental r
    WHERE r.return_date IS NOT NULL
) r
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
WHERE i.store_id IN (:store) AND c.name IN (:kategori)
GROUP BY c.name ORDER BY persen_telat DESC;

-- Jumlah pelanggan di atas rata-rata belanja
WITH belanja AS (
    SELECT cu.customer_id, SUM(p.amount) AS total_belanja
    FROM payment p
    JOIN rental r ON p.rental_id = r.rental_id
    JOIN inventory i ON r.inventory_id = i.inventory_id
    JOIN film f ON i.film_id = f.film_id
    JOIN film_category fc ON f.film_id = fc.film_id
    JOIN category c ON fc.category_id = c.category_id
    JOIN customer cu ON p.customer_id = cu.customer_id
    WHERE i.store_id IN (:store) AND c.name IN (:kategori)
    GROUP BY cu.customer_id
)
SELECT COUNT(*) AS jumlah,
       (SELECT AVG(total_belanja) FROM belanja) AS rata_rata
FROM belanja
WHERE total_belanja > (SELECT AVG(total_belanja) FROM belanja);

-- Ranking pendapatan per toko dan kontribusi
WITH pendapatan_toko AS (
    SELECT i.store_id AS toko, SUM(p.amount) AS pendapatan
    FROM payment p
    JOIN rental r ON p.rental_id = r.rental_id
    JOIN inventory i ON r.inventory_id = i.inventory_id
    JOIN film f ON i.film_id = f.film_id
    JOIN film_category fc ON f.film_id = fc.film_id
    JOIN category c ON fc.category_id = c.category_id
    WHERE i.store_id IN (:store) AND c.name IN (:kategori)
    GROUP BY i.store_id
)
SELECT toko, pendapatan,
       RANK() OVER (ORDER BY pendapatan DESC) AS peringkat,
       ROUND(100 * pendapatan / SUM(pendapatan) OVER (), 1) AS persen
FROM pendapatan_toko
ORDER BY peringkat;
