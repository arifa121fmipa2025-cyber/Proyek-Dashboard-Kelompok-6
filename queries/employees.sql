-- Query SQL Dashboard Employees
-- Berasal dari pages/2_Employees.py
-- Dashboard menerapkan filter dept_name dan title_name secara dinamis.
-- Data aktif menggunakan to_date = '9999-01-01'.

-- Pilihan filter departemen
SELECT DISTINCT dept_name FROM departments ORDER BY dept_name;

-- Pilihan filter jabatan aktif
SELECT DISTINCT title FROM titles
WHERE to_date = '9999-01-01'
ORDER BY title;

-- KPI: pegawai aktif, rata-rata gaji aktif, jumlah departemen
SELECT COUNT(DISTINCT e.emp_no) AS total_pegawai,
       COALESCE(ROUND(AVG(s.salary), 2), 0) AS rata_rata_gaji,
       COUNT(DISTINCT d.dept_no) AS jumlah_departemen
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
  AND s.to_date = '9999-01-01';

-- Rata-rata gaji per departemen
SELECT d.dept_name AS departemen,
       ROUND(AVG(s.salary), 2) AS rata_rata_gaji,
       COUNT(DISTINCT e.emp_no) AS jumlah_pegawai
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
  AND s.to_date = '9999-01-01'
GROUP BY d.dept_no, d.dept_name
ORDER BY rata_rata_gaji DESC;

-- Tren rata-rata gaji berdasarkan tahun
SELECT YEAR(s.from_date) AS tahun,
       ROUND(AVG(s.salary), 2) AS rata_rata_gaji
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
GROUP BY YEAR(s.from_date)
ORDER BY tahun;

-- Jumlah pegawai per jabatan
SELECT t.title AS jabatan,
       COUNT(DISTINCT e.emp_no) AS jumlah_pegawai
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
GROUP BY t.title
ORDER BY jumlah_pegawai DESC;

-- Tabel 100 pegawai aktif dengan gaji tertinggi
SELECT e.emp_no AS id_pegawai,
       CONCAT(e.first_name, ' ', e.last_name) AS nama_pegawai,
       d.dept_name AS departemen,
       t.title AS jabatan,
       s.salary AS gaji_aktif_usd
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
  AND s.to_date = '9999-01-01'
ORDER BY s.salary DESC
LIMIT 100;

-- Eksplorasi query SQL yang tersedia pada dashboard
-- 1. Total pegawai aktif
SELECT COUNT(DISTINCT e.emp_no) AS total_pegawai
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01';

-- 2. Jumlah pegawai berdasarkan gender
SELECT e.gender, COUNT(DISTINCT e.emp_no) AS jumlah
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
GROUP BY e.gender;

-- 3. Jumlah pegawai per departemen
SELECT d.dept_name, COUNT(DISTINCT e.emp_no) AS jumlah
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
GROUP BY d.dept_name
ORDER BY jumlah DESC;

-- 5. Statistik gaji aktif (min, max, average)
SELECT MIN(s.salary) AS gaji_minimum,
       MAX(s.salary) AS gaji_maksimum,
       ROUND(AVG(s.salary), 2) AS rata_rata_gaji
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
  AND s.to_date = '9999-01-01';

-- 7. Jumlah pegawai berdasarkan tahun perekrutan
SELECT YEAR(e.hire_date) AS tahun,
       COUNT(DISTINCT e.emp_no) AS jumlah_pegawai
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
GROUP BY YEAR(e.hire_date)
ORDER BY tahun;

-- 9. Sepuluh pegawai dengan gaji tertinggi
SELECT e.emp_no,
       CONCAT(e.first_name, ' ', e.last_name) AS nama,
       s.salary
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
  AND s.to_date = '9999-01-01'
ORDER BY s.salary DESC
LIMIT 10;

-- 10. Ringkasan pegawai dan gaji per jabatan
SELECT t.title,
       COUNT(DISTINCT e.emp_no) AS jumlah_pegawai,
       ROUND(AVG(s.salary), 2) AS rata_rata_gaji
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01'
  AND t.to_date = '9999-01-01'
  AND s.to_date = '9999-01-01'
GROUP BY t.title
ORDER BY jumlah_pegawai DESC;
