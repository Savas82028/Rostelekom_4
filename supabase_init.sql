-- Выполните этот скрипт в Supabase SQL Editor (Dashboard → SQL Editor → New query)
-- для создания таблиц приложения Ростелеком.

-- Пользователи (логин/пароль/роль)
CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    login VARCHAR(80) UNIQUE NOT NULL,
    password VARCHAR(256) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'Менеджер по продажам',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Ячейки карты склада ("row" — зарезервированное слово в PostgreSQL)
CREATE TABLE IF NOT EXISTS warehouse_map_cells (
    id BIGSERIAL PRIMARY KEY,
    "row" INTEGER NOT NULL,
    "col" INTEGER NOT NULL,
    robot_id VARCHAR(50),
    robot_info VARCHAR(255),
    cell_type VARCHAR(50) DEFAULT 'empty',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Поступления товара
CREATE TABLE IF NOT EXISTS receipts (
    id BIGSERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    supplier VARCHAR(200),
    receipt_date TIMESTAMPTZ DEFAULT NOW(),
    notes VARCHAR(500)
);

-- ИИ-прогнозы
CREATE TABLE IF NOT EXISTS ai_prognoz (
    id BIGSERIAL PRIMARY KEY,
    prognoz_text TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Данные роботов (для будущего использования)
CREATE TABLE IF NOT EXISTS robot_data (
    id BIGSERIAL PRIMARY KEY,
    robot_id VARCHAR(50) NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    zone VARCHAR(10) NOT NULL,
    "row" INTEGER NOT NULL,
    shelf INTEGER NOT NULL,
    scan_results TEXT,
    battery_level FLOAT,
    next_checkpoint VARCHAR(50),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Отключаем RLS для доступа через API key (или настройте политики под ваши нужды)
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE warehouse_map_cells ENABLE ROW LEVEL SECURITY;
ALTER TABLE receipts ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_prognoz ENABLE ROW LEVEL SECURITY;
ALTER TABLE robot_data ENABLE ROW LEVEL SECURITY;

-- Политика: разрешить все операции через API key
DROP POLICY IF EXISTS "Allow all for service" ON users;
DROP POLICY IF EXISTS "Allow all for service" ON warehouse_map_cells;
DROP POLICY IF EXISTS "Allow all for service" ON receipts;
DROP POLICY IF EXISTS "Allow all for service" ON ai_prognoz;
DROP POLICY IF EXISTS "Allow all for service" ON robot_data;

CREATE POLICY "Allow all for service" ON users FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Allow all for service" ON warehouse_map_cells FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Allow all for service" ON receipts FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Allow all for service" ON ai_prognoz FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Allow all for service" ON robot_data FOR ALL USING (true) WITH CHECK (true);

-- Админ создаётся автоматически при первом запуске приложения.

-- Если таблица users уже создана с колонкой password_hash, выполните миграцию:
-- ALTER TABLE users RENAME COLUMN password_hash TO password;
