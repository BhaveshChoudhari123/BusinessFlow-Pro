-- Reference DDL. Use Alembic for installation.
CREATE TABLE companies (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	name VARCHAR NOT NULL, 
	settings JSON, 
	demo BOOLEAN, 
	PRIMARY KEY (id)
);
CREATE TABLE heartbeats (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	process VARCHAR, 
	PRIMARY KEY (id), 
	UNIQUE (process)
);
CREATE TABLE users (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	email VARCHAR NOT NULL, 
	name VARCHAR NOT NULL, 
	password_hash VARCHAR NOT NULL, 
	verified BOOLEAN, 
	active BOOLEAN, 
	otp VARCHAR, 
	photo BYTEA, 
	preferences JSON, 
	PRIMARY KEY (id), 
	UNIQUE (email)
);
CREATE TABLE audit (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	actor INTEGER, 
	entity VARCHAR NOT NULL, 
	record_id INTEGER NOT NULL, 
	request_id VARCHAR NOT NULL, 
	ip VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(actor) REFERENCES users (id)
);
CREATE INDEX ix_audit_actor ON audit (actor);
CREATE INDEX ix_audit_company_id ON audit (company_id);
CREATE INDEX ix_audit_date ON audit (date);
CREATE INDEX ix_audit_name ON audit (name);
CREATE INDEX ix_audit_period ON audit (company_id, date, status);
CREATE TABLE commands (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	key VARCHAR NOT NULL, 
	result JSON NOT NULL, 
	actor INTEGER NOT NULL, 
	fingerprint VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, key), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(actor) REFERENCES users (id)
);
CREATE INDEX ix_commands_actor ON commands (actor);
CREATE INDEX ix_commands_company_id ON commands (company_id);
CREATE INDEX ix_commands_date ON commands (date);
CREATE INDEX ix_commands_name ON commands (name);
CREATE INDEX ix_commands_period ON commands (company_id, date, status);
CREATE TABLE departments (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_departments_company_id ON departments (company_id);
CREATE INDEX ix_departments_date ON departments (date);
CREATE INDEX ix_departments_name ON departments (name);
CREATE INDEX ix_departments_period ON departments (company_id, date, status);
CREATE TABLE events (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	external_id VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, external_id), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_events_company_id ON events (company_id);
CREATE INDEX ix_events_date ON events (date);
CREATE INDEX ix_events_name ON events (name);
CREATE INDEX ix_events_period ON events (company_id, date, status);
CREATE TABLE expenses (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	category VARCHAR NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	method VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_expenses_company_id ON expenses (company_id);
CREATE INDEX ix_expenses_date ON expenses (date);
CREATE INDEX ix_expenses_name ON expenses (name);
CREATE INDEX ix_expenses_period ON expenses (company_id, date, status);
CREATE TABLE files (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	entity VARCHAR NOT NULL, 
	record_id INTEGER NOT NULL, 
	mime VARCHAR NOT NULL, 
	content BYTEA NOT NULL, 
	storage_key VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, storage_key), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_files_company_id ON files (company_id);
CREATE INDEX ix_files_date ON files (date);
CREATE INDEX ix_files_name ON files (name);
CREATE INDEX ix_files_period ON files (company_id, date, status);
CREATE TABLE imports (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	fingerprint VARCHAR NOT NULL, 
	source VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, fingerprint), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_imports_company_id ON imports (company_id);
CREATE INDEX ix_imports_date ON imports (date);
CREATE INDEX ix_imports_name ON imports (name);
CREATE INDEX ix_imports_period ON imports (company_id, date, status);
CREATE TABLE keys (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	user_id INTEGER NOT NULL, 
	digest VARCHAR, 
	scope VARCHAR NOT NULL, 
	expires TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	UNIQUE (digest)
);
CREATE INDEX ix_keys_company_id ON keys (company_id);
CREATE INDEX ix_keys_date ON keys (date);
CREATE INDEX ix_keys_name ON keys (name);
CREATE INDEX ix_keys_period ON keys (company_id, date, status);
CREATE INDEX ix_keys_user_id ON keys (user_id);
CREATE TABLE memberships (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	role VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, user_id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE INDEX ix_memberships_company_id ON memberships (company_id);
CREATE INDEX ix_memberships_user_id ON memberships (user_id);
CREATE TABLE messages (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	author INTEGER NOT NULL, 
	thread VARCHAR NOT NULL, 
	question VARCHAR NOT NULL, 
	answer VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(author) REFERENCES users (id)
);
CREATE INDEX ix_messages_author ON messages (author);
CREATE INDEX ix_messages_company_id ON messages (company_id);
CREATE INDEX ix_messages_date ON messages (date);
CREATE INDEX ix_messages_name ON messages (name);
CREATE INDEX ix_messages_period ON messages (company_id, date, status);
CREATE TABLE notes (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	entity VARCHAR NOT NULL, 
	record_id INTEGER NOT NULL, 
	author INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(author) REFERENCES users (id)
);
CREATE INDEX ix_notes_author ON notes (author);
CREATE INDEX ix_notes_company_id ON notes (company_id);
CREATE INDEX ix_notes_date ON notes (date);
CREATE INDEX ix_notes_name ON notes (name);
CREATE INDEX ix_notes_period ON notes (company_id, date, status);
CREATE TABLE outbox (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	recipient VARCHAR NOT NULL, 
	subject VARCHAR NOT NULL, 
	body VARCHAR NOT NULL, 
	attachment BYTEA, 
	tries INTEGER, 
	next_at TIMESTAMP WITHOUT TIME ZONE, 
	sent BOOLEAN, 
	company_id INTEGER, 
	dedupe VARCHAR, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	UNIQUE (dedupe)
);
CREATE INDEX ix_outbox_company_id ON outbox (company_id);
CREATE TABLE reviews (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_reviews_company_id ON reviews (company_id);
CREATE INDEX ix_reviews_date ON reviews (date);
CREATE INDEX ix_reviews_name ON reviews (name);
CREATE INDEX ix_reviews_period ON reviews (company_id, date, status);
CREATE TABLE sessions (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	digest VARCHAR, 
	expires TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	UNIQUE (digest)
);
CREATE INDEX ix_sessions_company_id ON sessions (company_id);
CREATE INDEX ix_sessions_user_id ON sessions (user_id);
CREATE TABLE settlements (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	reference VARCHAR NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	source VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_settlements_company_id ON settlements (company_id);
CREATE INDEX ix_settlements_date ON settlements (date);
CREATE INDEX ix_settlements_name ON settlements (name);
CREATE INDEX ix_settlements_period ON settlements (company_id, date, status);
CREATE TABLE suppliers (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_suppliers_company_id ON suppliers (company_id);
CREATE INDEX ix_suppliers_date ON suppliers (date);
CREATE INDEX ix_suppliers_name ON suppliers (name);
CREATE INDEX ix_suppliers_period ON suppliers (company_id, date, status);
CREATE TABLE tokens (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	digest VARCHAR, 
	kind VARCHAR NOT NULL, 
	email VARCHAR NOT NULL, 
	role VARCHAR, 
	company_id INTEGER, 
	expires TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (digest), 
	FOREIGN KEY(company_id) REFERENCES companies (id)
);
CREATE INDEX ix_tokens_company_id ON tokens (company_id);
CREATE TABLE cases (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	priority VARCHAR NOT NULL, 
	owner INTEGER, 
	recovered NUMERIC(18, 2) NOT NULL, 
	loss NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(owner) REFERENCES memberships (id)
);
CREATE INDEX ix_cases_company_id ON cases (company_id);
CREATE INDEX ix_cases_date ON cases (date);
CREATE INDEX ix_cases_name ON cases (name);
CREATE INDEX ix_cases_owner ON cases (owner);
CREATE INDEX ix_cases_period ON cases (company_id, date, status);
CREATE TABLE customers (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	owner INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(owner) REFERENCES memberships (id)
);
CREATE INDEX ix_customers_company_id ON customers (company_id);
CREATE INDEX ix_customers_date ON customers (date);
CREATE INDEX ix_customers_name ON customers (name);
CREATE INDEX ix_customers_owner ON customers (owner);
CREATE INDEX ix_customers_period ON customers (company_id, date, status);
CREATE TABLE employees (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	member_id INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(member_id) REFERENCES memberships (id)
);
CREATE INDEX ix_employees_company_id ON employees (company_id);
CREATE INDEX ix_employees_date ON employees (date);
CREATE INDEX ix_employees_member_id ON employees (member_id);
CREATE INDEX ix_employees_name ON employees (name);
CREATE INDEX ix_employees_period ON employees (company_id, date, status);
CREATE TABLE exports (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	member_id INTEGER NOT NULL, 
	role VARCHAR NOT NULL, 
	fmt VARCHAR NOT NULL, 
	start VARCHAR NOT NULL, 
	"end" VARCHAR NOT NULL, 
	content BYTEA, 
	tries INTEGER, 
	next_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(member_id) REFERENCES memberships (id)
);
CREATE INDEX ix_exports_company_id ON exports (company_id);
CREATE INDEX ix_exports_date ON exports (date);
CREATE INDEX ix_exports_member_id ON exports (member_id);
CREATE INDEX ix_exports_name ON exports (name);
CREATE INDEX ix_exports_period ON exports (company_id, date, status);
CREATE TABLE notifications (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	member_id INTEGER NOT NULL, 
	target VARCHAR NOT NULL, 
	code VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (member_id, code), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(member_id) REFERENCES memberships (id)
);
CREATE INDEX ix_notifications_company_id ON notifications (company_id);
CREATE INDEX ix_notifications_date ON notifications (date);
CREATE INDEX ix_notifications_member_id ON notifications (member_id);
CREATE INDEX ix_notifications_name ON notifications (name);
CREATE INDEX ix_notifications_period ON notifications (company_id, date, status);
CREATE TABLE products (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	sku VARCHAR NOT NULL, 
	category VARCHAR NOT NULL, 
	supplier_id INTEGER, 
	price NUMERIC(18, 2) NOT NULL, 
	cost NUMERIC(18, 2) NOT NULL, 
	tax NUMERIC(18, 2) NOT NULL, 
	stock INTEGER NOT NULL, 
	reserved INTEGER NOT NULL, 
	reorder INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, sku), 
	CHECK (stock >= reserved and reserved >= 0), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(supplier_id) REFERENCES suppliers (id)
);
CREATE INDEX ix_products_company_id ON products (company_id);
CREATE INDEX ix_products_date ON products (date);
CREATE INDEX ix_products_name ON products (name);
CREATE INDEX ix_products_period ON products (company_id, date, status);
CREATE INDEX ix_products_supplier_id ON products (supplier_id);
CREATE TABLE purchases (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	supplier_id INTEGER NOT NULL, 
	due VARCHAR NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	paid NUMERIC(18, 2) NOT NULL, 
	received NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(supplier_id) REFERENCES suppliers (id)
);
CREATE INDEX ix_purchases_company_id ON purchases (company_id);
CREATE INDEX ix_purchases_date ON purchases (date);
CREATE INDEX ix_purchases_name ON purchases (name);
CREATE INDEX ix_purchases_period ON purchases (company_id, date, status);
CREATE INDEX ix_purchases_supplier_id ON purchases (supplier_id);
CREATE TABLE tasks (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	owner INTEGER NOT NULL, 
	due VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(owner) REFERENCES memberships (id)
);
CREATE INDEX ix_tasks_company_id ON tasks (company_id);
CREATE INDEX ix_tasks_date ON tasks (date);
CREATE INDEX ix_tasks_name ON tasks (name);
CREATE INDEX ix_tasks_owner ON tasks (owner);
CREATE INDEX ix_tasks_period ON tasks (company_id, date, status);
CREATE TABLE bins (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	product_id INTEGER NOT NULL, 
	qty INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, product_id, name), 
	CHECK (qty>=0), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
CREATE INDEX ix_bins_company_id ON bins (company_id);
CREATE INDEX ix_bins_date ON bins (date);
CREATE INDEX ix_bins_name ON bins (name);
CREATE INDEX ix_bins_period ON bins (company_id, date, status);
CREATE INDEX ix_bins_product_id ON bins (product_id);
CREATE TABLE leads (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	owner INTEGER, 
	amount NUMERIC(18, 2) NOT NULL, 
	due VARCHAR, 
	customer_id INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(owner) REFERENCES memberships (id), 
	FOREIGN KEY(customer_id) REFERENCES customers (id)
);
CREATE INDEX ix_leads_company_id ON leads (company_id);
CREATE INDEX ix_leads_customer_id ON leads (customer_id);
CREATE INDEX ix_leads_date ON leads (date);
CREATE INDEX ix_leads_name ON leads (name);
CREATE INDEX ix_leads_owner ON leads (owner);
CREATE INDEX ix_leads_period ON leads (company_id, date, status);
CREATE TABLE movements (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	product_id INTEGER NOT NULL, 
	before INTEGER NOT NULL, 
	change INTEGER NOT NULL, 
	after INTEGER NOT NULL, 
	reserved INTEGER NOT NULL, 
	reason VARCHAR NOT NULL, 
	actor INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(actor) REFERENCES users (id)
);
CREATE INDEX ix_movements_actor ON movements (actor);
CREATE INDEX ix_movements_company_id ON movements (company_id);
CREATE INDEX ix_movements_date ON movements (date);
CREATE INDEX ix_movements_name ON movements (name);
CREATE INDEX ix_movements_period ON movements (company_id, date, status);
CREATE INDEX ix_movements_product_id ON movements (product_id);
CREATE TABLE orders (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	customer_id INTEGER NOT NULL, 
	method VARCHAR NOT NULL, 
	subtotal NUMERIC(18, 2) NOT NULL, 
	discount NUMERIC(18, 2) NOT NULL, 
	tax NUMERIC(18, 2) NOT NULL, 
	shipping NUMERIC(18, 2) NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	paid NUMERIC(18, 2) NOT NULL, 
	returned NUMERIC(18, 2) NOT NULL, 
	refunded NUMERIC(18, 2) NOT NULL, 
	payment_status VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(customer_id) REFERENCES customers (id)
);
CREATE INDEX ix_orders_company_id ON orders (company_id);
CREATE INDEX ix_orders_customer_id ON orders (customer_id);
CREATE INDEX ix_orders_date ON orders (date);
CREATE INDEX ix_orders_name ON orders (name);
CREATE INDEX ix_orders_period ON orders (company_id, date, status);
CREATE TABLE purchase_items (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	purchase_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	qty INTEGER NOT NULL, 
	received INTEGER NOT NULL, 
	cost NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(purchase_id) REFERENCES purchases (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
CREATE INDEX ix_purchase_items_company_id ON purchase_items (company_id);
CREATE INDEX ix_purchase_items_date ON purchase_items (date);
CREATE INDEX ix_purchase_items_name ON purchase_items (name);
CREATE INDEX ix_purchase_items_period ON purchase_items (company_id, date, status);
CREATE INDEX ix_purchase_items_product_id ON purchase_items (product_id);
CREATE INDEX ix_purchase_items_purchase_id ON purchase_items (purchase_id);
CREATE TABLE recoveries (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	case_id INTEGER NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(case_id) REFERENCES cases (id)
);
CREATE INDEX ix_recoveries_case_id ON recoveries (case_id);
CREATE INDEX ix_recoveries_company_id ON recoveries (company_id);
CREATE INDEX ix_recoveries_date ON recoveries (date);
CREATE INDEX ix_recoveries_name ON recoveries (name);
CREATE INDEX ix_recoveries_period ON recoveries (company_id, date, status);
CREATE TABLE expected (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	order_id INTEGER, 
	gross NUMERIC(18, 2) NOT NULL, 
	refund NUMERIC(18, 2) NOT NULL, 
	commission NUMERIC(18, 2) NOT NULL, 
	fees NUMERIC(18, 2) NOT NULL, 
	deductions NUMERIC(18, 2) NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, order_id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id)
);
CREATE INDEX ix_expected_company_id ON expected (company_id);
CREATE INDEX ix_expected_date ON expected (date);
CREATE INDEX ix_expected_name ON expected (name);
CREATE INDEX ix_expected_order_id ON expected (order_id);
CREATE INDEX ix_expected_period ON expected (company_id, date, status);
CREATE TABLE history (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	order_id INTEGER NOT NULL, 
	actor INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(actor) REFERENCES users (id)
);
CREATE INDEX ix_history_actor ON history (actor);
CREATE INDEX ix_history_company_id ON history (company_id);
CREATE INDEX ix_history_date ON history (date);
CREATE INDEX ix_history_name ON history (name);
CREATE INDEX ix_history_order_id ON history (order_id);
CREATE INDEX ix_history_period ON history (company_id, date, status);
CREATE TABLE invoices (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	order_id INTEGER NOT NULL, 
	due VARCHAR NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	balance NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, order_id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id)
);
CREATE INDEX ix_invoices_company_id ON invoices (company_id);
CREATE INDEX ix_invoices_date ON invoices (date);
CREATE INDEX ix_invoices_name ON invoices (name);
CREATE INDEX ix_invoices_order_id ON invoices (order_id);
CREATE INDEX ix_invoices_period ON invoices (company_id, date, status);
CREATE TABLE items (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	order_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	qty INTEGER NOT NULL, 
	returned INTEGER NOT NULL, 
	price NUMERIC(18, 2) NOT NULL, 
	cost NUMERIC(18, 2) NOT NULL, 
	tax_rate NUMERIC(18, 2) NOT NULL, 
	tax NUMERIC(18, 2) NOT NULL, 
	discount NUMERIC(18, 2) NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
CREATE INDEX ix_items_company_id ON items (company_id);
CREATE INDEX ix_items_date ON items (date);
CREATE INDEX ix_items_name ON items (name);
CREATE INDEX ix_items_order_id ON items (order_id);
CREATE INDEX ix_items_period ON items (company_id, date, status);
CREATE INDEX ix_items_product_id ON items (product_id);
CREATE TABLE ledger (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	order_id INTEGER, 
	account VARCHAR NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	actor INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(actor) REFERENCES users (id)
);
CREATE INDEX ix_ledger_actor ON ledger (actor);
CREATE INDEX ix_ledger_company_id ON ledger (company_id);
CREATE INDEX ix_ledger_date ON ledger (date);
CREATE INDEX ix_ledger_name ON ledger (name);
CREATE INDEX ix_ledger_order_id ON ledger (order_id);
CREATE INDEX ix_ledger_period ON ledger (company_id, date, status);
CREATE TABLE payments (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	order_id INTEGER, 
	purchase_id INTEGER, 
	method VARCHAR NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, name), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(purchase_id) REFERENCES purchases (id)
);
CREATE INDEX ix_payments_company_id ON payments (company_id);
CREATE INDEX ix_payments_date ON payments (date);
CREATE INDEX ix_payments_name ON payments (name);
CREATE INDEX ix_payments_order_id ON payments (order_id);
CREATE INDEX ix_payments_period ON payments (company_id, date, status);
CREATE INDEX ix_payments_purchase_id ON payments (purchase_id);
CREATE TABLE receipts (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	purchase_id INTEGER NOT NULL, 
	item_id INTEGER NOT NULL, 
	qty INTEGER NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(purchase_id) REFERENCES purchases (id), 
	FOREIGN KEY(item_id) REFERENCES purchase_items (id)
);
CREATE INDEX ix_receipts_company_id ON receipts (company_id);
CREATE INDEX ix_receipts_date ON receipts (date);
CREATE INDEX ix_receipts_item_id ON receipts (item_id);
CREATE INDEX ix_receipts_name ON receipts (name);
CREATE INDEX ix_receipts_period ON receipts (company_id, date, status);
CREATE INDEX ix_receipts_purchase_id ON receipts (purchase_id);
CREATE TABLE allocations (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	expected_id INTEGER NOT NULL, 
	settlement_id INTEGER NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (company_id, settlement_id, expected_id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(expected_id) REFERENCES expected (id), 
	FOREIGN KEY(settlement_id) REFERENCES settlements (id)
);
CREATE INDEX ix_allocations_company_id ON allocations (company_id);
CREATE INDEX ix_allocations_date ON allocations (date);
CREATE INDEX ix_allocations_expected_id ON allocations (expected_id);
CREATE INDEX ix_allocations_name ON allocations (name);
CREATE INDEX ix_allocations_period ON allocations (company_id, date, status);
CREATE INDEX ix_allocations_settlement_id ON allocations (settlement_id);
CREATE TABLE returns (
	id SERIAL NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	company_id INTEGER NOT NULL, 
	name VARCHAR NOT NULL, 
	date VARCHAR(10) NOT NULL, 
	status VARCHAR NOT NULL, 
	details JSON NOT NULL, 
	order_id INTEGER NOT NULL, 
	item_id INTEGER NOT NULL, 
	qty INTEGER NOT NULL, 
	amount NUMERIC(18, 2) NOT NULL, 
	condition VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(item_id) REFERENCES items (id)
);
CREATE INDEX ix_returns_company_id ON returns (company_id);
CREATE INDEX ix_returns_date ON returns (date);
CREATE INDEX ix_returns_item_id ON returns (item_id);
CREATE INDEX ix_returns_name ON returns (name);
CREATE INDEX ix_returns_order_id ON returns (order_id);
CREATE INDEX ix_returns_period ON returns (company_id, date, status);
