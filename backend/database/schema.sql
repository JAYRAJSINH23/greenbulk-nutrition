-- ============================================================
-- GreenBulk Nutrition - MySQL Database Schema
-- Run: mysql -u root -p < schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS greenbulk_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE greenbulk_db;

-- ─── Users Table ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(150) NOT NULL UNIQUE,
    phone       VARCHAR(20),
    password    VARCHAR(255) NOT NULL,        -- bcrypt hashed
    role        ENUM('user', 'admin') DEFAULT 'user',
    avatar      VARCHAR(255),
    is_active   BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_role  (role)
);

-- ─── User Addresses ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS addresses (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    label       VARCHAR(50) DEFAULT 'Home',    -- Home / Office / etc.
    name        VARCHAR(100) NOT NULL,
    phone       VARCHAR(20),
    line1       VARCHAR(255) NOT NULL,
    line2       VARCHAR(255),
    city        VARCHAR(100) NOT NULL,
    state       VARCHAR(100) NOT NULL,
    pincode     VARCHAR(10) NOT NULL,
    country     VARCHAR(50) DEFAULT 'India',
    is_default  BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id)
);

-- ─── Categories Table ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS categories (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    slug        VARCHAR(100) NOT NULL UNIQUE,
    icon        VARCHAR(50),
    description TEXT,
    sort_order  INT DEFAULT 0,
    is_active   BOOLEAN DEFAULT TRUE
);

-- ─── Products Table ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS products (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    slug            VARCHAR(255) NOT NULL UNIQUE,
    short_desc      VARCHAR(500),
    description     TEXT,
    category_id     INT,
    price           DECIMAL(10, 2) NOT NULL,
    original_price  DECIMAL(10, 2),
    discount_pct    INT GENERATED ALWAYS AS (
                        CASE WHEN original_price > 0
                        THEN ROUND((1 - price/original_price)*100)
                        ELSE 0 END
                    ) VIRTUAL,
    stock           INT DEFAULT 0,
    sku             VARCHAR(100) UNIQUE,
    badge           VARCHAR(50),                -- 'Best Seller', 'New', 'Sale', 'Premium'
    status          ENUM('published','draft','archived') DEFAULT 'published',
    is_featured     BOOLEAN DEFAULT FALSE,
    rating          DECIMAL(3,2) DEFAULT 0.00,
    review_count    INT DEFAULT 0,
    meta_title      VARCHAR(255),
    meta_desc       VARCHAR(500),
    tags            TEXT,                        -- comma-separated
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
    INDEX idx_slug      (slug),
    INDEX idx_status    (status),
    INDEX idx_category  (category_id),
    INDEX idx_featured  (is_featured),
    FULLTEXT INDEX idx_search (name, description, tags)
);

-- ─── Product Images ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS product_images (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    product_id  INT NOT NULL,
    url         VARCHAR(500) NOT NULL,
    alt_text    VARCHAR(255),
    sort_order  INT DEFAULT 0,
    is_main     BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product_id (product_id)
);

-- ─── Product Variants ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS product_variants (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    product_id  INT NOT NULL,
    name        VARCHAR(100) NOT NULL,   -- e.g., 'Chocolate - 1kg'
    flavour     VARCHAR(100),
    size        VARCHAR(50),             -- e.g., '1 kg', '2 kg'
    price       DECIMAL(10,2),           -- override price if different
    stock       INT DEFAULT 0,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product_id (product_id)
);

-- ─── Nutrition Facts ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS nutrition_facts (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    product_id      INT NOT NULL,
    serving_size    VARCHAR(50),         -- e.g., '33g'
    servings        INT,
    nutrient        VARCHAR(100) NOT NULL,
    per_serving     VARCHAR(50),
    per_100g        VARCHAR(50),
    sort_order      INT DEFAULT 0,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- ─── Orders Table ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    order_number        VARCHAR(20) NOT NULL UNIQUE,   -- e.g., GBN00001
    user_id             INT,
    guest_email         VARCHAR(150),
    -- Address snapshot (captured at order time)
    ship_name           VARCHAR(100) NOT NULL,
    ship_phone          VARCHAR(20)  NOT NULL,
    ship_line1          VARCHAR(255) NOT NULL,
    ship_line2          VARCHAR(255),
    ship_city           VARCHAR(100) NOT NULL,
    ship_state          VARCHAR(100) NOT NULL,
    ship_pincode        VARCHAR(10)  NOT NULL,
    -- Financials
    subtotal            DECIMAL(10,2) NOT NULL,
    discount_amount     DECIMAL(10,2) DEFAULT 0,
    coupon_code         VARCHAR(50),
    shipping_charge     DECIMAL(10,2) DEFAULT 0,
    total               DECIMAL(10,2) NOT NULL,
    -- Status
    status              ENUM('pending','processing','shipped','delivered','cancelled','refunded') DEFAULT 'pending',
    payment_method      ENUM('razorpay','cod','card','upi','netbanking') NOT NULL,
    payment_status      ENUM('pending','paid','failed','refunded') DEFAULT 'pending',
    -- Razorpay
    razorpay_order_id   VARCHAR(100),
    razorpay_payment_id VARCHAR(100),
    razorpay_signature  VARCHAR(255),
    -- Tracking
    tracking_number     VARCHAR(100),
    tracking_url        VARCHAR(500),
    notes               TEXT,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_user_id       (user_id),
    INDEX idx_order_number  (order_number),
    INDEX idx_status        (status)
);

-- ─── Order Items ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS order_items (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    order_id    INT NOT NULL,
    product_id  INT,
    variant_id  INT,
    name        VARCHAR(255) NOT NULL,   -- snapshot at order time
    variant     VARCHAR(100),
    price       DECIMAL(10,2) NOT NULL,  -- price at order time
    qty         INT NOT NULL DEFAULT 1,
    subtotal    DECIMAL(10,2) GENERATED ALWAYS AS (price * qty) STORED,
    image       VARCHAR(500),
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL,
    INDEX idx_order_id (order_id)
);

-- ─── Reviews ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS reviews (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    product_id  INT NOT NULL,
    user_id     INT,
    order_id    INT,
    rating      TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    title       VARCHAR(255),
    body        TEXT,
    is_verified BOOLEAN DEFAULT FALSE,
    is_approved BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_product_id (product_id)
);

-- ─── Wishlist ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS wishlist (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    product_id  INT NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_user_product (user_id, product_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- ─── Coupons ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS coupons (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    code            VARCHAR(50) NOT NULL UNIQUE,
    type            ENUM('percentage','fixed') DEFAULT 'percentage',
    value           DECIMAL(10,2) NOT NULL,         -- % or fixed ₹
    min_order       DECIMAL(10,2) DEFAULT 0,
    max_discount    DECIMAL(10,2),                  -- cap for percentage
    usage_limit     INT DEFAULT 1000,
    used_count      INT DEFAULT 0,
    valid_from      DATE,
    valid_until     DATE,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_code (code)
);

-- ─── Newsletter Subscribers ───────────────────────────────────
CREATE TABLE IF NOT EXISTS newsletter (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    email       VARCHAR(150) NOT NULL UNIQUE,
    is_active   BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ─── Seed: Default Admin ──────────────────────────────────────
-- Password: Admin@123 (hashed with bcrypt)
INSERT IGNORE INTO users (name, email, phone, password, role) VALUES
('Super Admin', 'admin@greenbulk.in', '+91 99999 99999',
 '$2b$12$evy3/TqxzB23lDpBmVhN/.Q5OJk5oB2b7VGa1Oo5Ot0TSKm.JXZS2', 'admin');

-- ─── Seed: Categories ────────────────────────────────────────
INSERT IGNORE INTO categories (name, slug, icon, description, sort_order) VALUES
('Whey Protein', 'whey', 'fa-dumbbell', 'Premium whey protein supplements', 1),
('Mass Gainer', 'mass', 'fa-weight-hanging', 'High calorie mass gainers', 2),
('Creatine', 'creatine', 'fa-atom', 'Creatine monohydrate and blends', 3),
('Pre-Workout', 'preworkout', 'fa-bolt', 'Pre-workout energy supplements', 4),
('BCAA / EAA', 'bcaa', 'fa-capsules', 'Amino acid supplements', 5),
('Vitamins', 'vitamins', 'fa-leaf', 'Vitamins and minerals', 6),
('Fat Burner', 'fatburner', 'fa-fire', 'Fat burning and weight loss', 7);

-- ─── Seed: Coupons ────────────────────────────────────────────
INSERT IGNORE INTO coupons (code, type, value, min_order) VALUES
('GREEN20', 'percentage', 20, 999),
('FIRST10', 'percentage', 10, 0),
('BULK15', 'percentage', 15, 2000),
('MEMBER15', 'percentage', 15, 500),
('FLAT200', 'fixed', 200, 1500);
