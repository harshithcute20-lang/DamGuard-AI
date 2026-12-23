CREATE DATABASE IF NOT EXISTS dam_watch;
USE dam_watch;
CREATE TABLE IF NOT EXISTS readings (
  id BIGINT AUTO_INCREMENT PRIMARY KEY, ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  water_level_pct FLOAT, seepage_lps FLOAT, vibration_mm_s FLOAT, tilt_deg FLOAT,
  rainfall_mm_h FLOAT, inflow_pct FLOAT, risk FLOAT, level VARCHAR(10));
CREATE TABLE IF NOT EXISTS alerts (
  id INT AUTO_INCREMENT PRIMARY KEY, ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  level VARCHAR(10), risk FLOAT, message TEXT);

-- Optional: a limited user instead of root
-- CREATE USER 'damwatch'@'localhost' IDENTIFIED BY 'choose-a-strong-password';
-- GRANT SELECT, INSERT ON dam_watch.* TO 'damwatch'@'localhost';
