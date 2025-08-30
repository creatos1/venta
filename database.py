"""
Database manager for the Sales Automation Platform
Handles all SQLite database operations
"""

import sqlite3
import os
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from contextlib import contextmanager

from models import Product, Sale, ComboRule, PostingSchedule, Customer, ChatMessage, APICredential

class DatabaseManager:
    """Manages all database operations"""
    
    def __init__(self, db_path: str = "sales_automation.db"):
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enable column access by name
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            self.logger.error(f"Database error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def initialize_database(self):
        """Initialize database tables"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Products table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    price REAL NOT NULL,
                    cost REAL DEFAULT 0,
                    stock INTEGER DEFAULT 0,
                    category TEXT,
                    image_url TEXT,
                    active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                ''')
                
                # Sales table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    customer_name TEXT,
                    customer_phone TEXT,
                    customer_email TEXT,
                    quantity INTEGER DEFAULT 1,
                    unit_price REAL NOT NULL,
                    total_amount REAL NOT NULL,
                    platform TEXT,
                    status TEXT DEFAULT 'pending',
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
                ''')
                
                # Combo rules table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS combo_rules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trigger_product_id INTEGER NOT NULL,
                    suggested_product_id INTEGER NOT NULL,
                    discount_percentage REAL DEFAULT 0,
                    rule_name TEXT,
                    active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (trigger_product_id) REFERENCES products (id),
                    FOREIGN KEY (suggested_product_id) REFERENCES products (id)
                )
                ''')
                
                # Posting schedules table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS posting_schedules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    platform TEXT NOT NULL,
                    scheduled_time TIMESTAMP,
                    message_template TEXT,
                    target_groups TEXT,
                    status TEXT DEFAULT 'pending',
                    last_posted TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
                ''')
                
                # Customers table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    phone TEXT,
                    email TEXT,
                    platform TEXT,
                    platform_id TEXT,
                    last_interaction TIMESTAMP,
                    total_purchases REAL DEFAULT 0,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                ''')
                
                # Chat messages table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    platform TEXT,
                    message_type TEXT DEFAULT 'text',
                    content TEXT,
                    is_from_customer BOOLEAN DEFAULT 1,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES customers (id)
                )
                ''')
                
                # API credentials table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS api_credentials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    service_name TEXT NOT NULL,
                    credential_key TEXT NOT NULL,
                    credential_value TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                ''')
                
                conn.commit()
                self.logger.info("Database initialized successfully")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize database: {e}")
            raise
    
    # Product operations
    def create_product(self, product: Product) -> int:
        """Create a new product"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO products (name, description, price, cost, stock, category, image_url, active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (product.name, product.description, product.price, product.cost, 
                  product.stock, product.category, product.image_url, product.active))
            conn.commit()
            return cursor.lastrowid or 0 or 0
    
    def get_product(self, product_id: int) -> Optional[Product]:
        """Get product by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
            row = cursor.fetchone()
            if row:
                return Product(
                    id=row['id'],
                    name=row['name'],
                    description=row['description'],
                    price=row['price'],
                    cost=row['cost'],
                    stock=row['stock'],
                    category=row['category'],
                    image_url=row['image_url'],
                    active=bool(row['active']),
                    created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
                    updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None
                )
        return None
    
    def get_all_products(self, active_only: bool = False) -> List[Product]:
        """Get all products"""
        products = []
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = 'SELECT * FROM products'
            if active_only:
                query += ' WHERE active = 1'
            query += ' ORDER BY name'
            
            cursor.execute(query)
            for row in cursor.fetchall():
                products.append(Product(
                    id=row['id'],
                    name=row['name'],
                    description=row['description'],
                    price=row['price'],
                    cost=row['cost'],
                    stock=row['stock'],
                    category=row['category'],
                    image_url=row['image_url'],
                    active=bool(row['active']),
                    created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
                    updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None
                ))
        return products
    
    def update_product(self, product: Product) -> bool:
        """Update a product"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE products 
                SET name=?, description=?, price=?, cost=?, stock=?, category=?, 
                    image_url=?, active=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            ''', (product.name, product.description, product.price, product.cost,
                  product.stock, product.category, product.image_url, product.active, product.id))
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_product(self, product_id: int) -> bool:
        """Delete a product"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    # Sale operations
    def create_sale(self, sale: Sale) -> int:
        """Create a new sale"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO sales (product_id, customer_name, customer_phone, customer_email,
                                 quantity, unit_price, total_amount, platform, status, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (sale.product_id, sale.customer_name, sale.customer_phone, sale.customer_email,
                  sale.quantity, sale.unit_price, sale.total_amount, sale.platform, sale.status, sale.notes))
            conn.commit()
            return cursor.lastrowid or 0
    
    def get_sales_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Sale]:
        """Get sales within date range"""
        sales = []
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM sales 
                WHERE created_at BETWEEN ? AND ?
                ORDER BY created_at DESC
            ''', (start_date.isoformat(), end_date.isoformat()))
            
            for row in cursor.fetchall():
                sales.append(Sale(
                    id=row['id'],
                    product_id=row['product_id'],
                    customer_name=row['customer_name'],
                    customer_phone=row['customer_phone'],
                    customer_email=row['customer_email'],
                    quantity=row['quantity'],
                    unit_price=row['unit_price'],
                    total_amount=row['total_amount'],
                    platform=row['platform'],
                    status=row['status'],
                    notes=row['notes'],
                    created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
                    updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None
                ))
        return sales
    
    def get_sales_analytics(self) -> Dict[str, Any]:
        """Get sales analytics data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total sales
            cursor.execute('SELECT COUNT(*) as total_sales, SUM(total_amount) as total_revenue FROM sales')
            totals = cursor.fetchone()
            
            # Sales by platform
            cursor.execute('''
                SELECT platform, COUNT(*) as count, SUM(total_amount) as revenue 
                FROM sales GROUP BY platform
            ''')
            platform_stats = cursor.fetchall()
            
            # Top selling products
            cursor.execute('''
                SELECT p.name, SUM(s.quantity) as total_sold, SUM(s.total_amount) as revenue
                FROM sales s
                JOIN products p ON s.product_id = p.id
                GROUP BY s.product_id, p.name
                ORDER BY total_sold DESC
                LIMIT 10
            ''')
            top_products = cursor.fetchall()
            
            return {
                'total_sales': totals['total_sales'] or 0,
                'total_revenue': totals['total_revenue'] or 0,
                'platform_stats': [dict(row) for row in platform_stats],
                'top_products': [dict(row) for row in top_products]
            }
    
    # Combo rule operations
    def create_combo_rule(self, combo_rule: ComboRule) -> int:
        """Create a new combo rule"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO combo_rules (trigger_product_id, suggested_product_id, 
                                       discount_percentage, rule_name, active)
                VALUES (?, ?, ?, ?, ?)
            ''', (combo_rule.trigger_product_id, combo_rule.suggested_product_id,
                  combo_rule.discount_percentage, combo_rule.rule_name, combo_rule.active))
            conn.commit()
            return cursor.lastrowid or 0
    
    def get_combo_suggestions(self, product_id: int) -> List[Dict[str, Any]]:
        """Get combo suggestions for a product"""
        suggestions = []
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT cr.*, p.name as suggested_product_name, p.price as suggested_product_price
                FROM combo_rules cr
                JOIN products p ON cr.suggested_product_id = p.id
                WHERE cr.trigger_product_id = ? AND cr.active = 1 AND p.active = 1
            ''', (product_id,))
            
            for row in cursor.fetchall():
                suggestions.append({
                    'rule_id': row['id'],
                    'suggested_product_id': row['suggested_product_id'],
                    'suggested_product_name': row['suggested_product_name'],
                    'original_price': row['suggested_product_price'],
                    'discount_percentage': row['discount_percentage'],
                    'discounted_price': row['suggested_product_price'] * (1 - row['discount_percentage'] / 100),
                    'rule_name': row['rule_name']
                })
        return suggestions
    
    # Customer operations
    def create_customer(self, customer: Customer) -> int:
        """Create a new customer"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO customers (name, phone, email, platform, platform_id, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (customer.name, customer.phone, customer.email, customer.platform, 
                  customer.platform_id, customer.notes))
            conn.commit()
            return cursor.lastrowid or 0
    
    def find_customer_by_platform(self, platform: str, platform_id: str) -> Optional[Customer]:
        """Find customer by platform and platform ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM customers 
                WHERE platform = ? AND platform_id = ?
            ''', (platform, platform_id))
            row = cursor.fetchone()
            if row:
                return Customer(
                    id=row['id'],
                    name=row['name'],
                    phone=row['phone'],
                    email=row['email'],
                    platform=row['platform'],
                    platform_id=row['platform_id'],
                    last_interaction=datetime.fromisoformat(row['last_interaction']) if row['last_interaction'] else None,
                    total_purchases=row['total_purchases'],
                    notes=row['notes'],
                    created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
                )
        return None
    
    def update_customer_interaction(self, customer_id: int):
        """Update customer last interaction timestamp"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE customers 
                SET last_interaction = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (customer_id,))
            conn.commit()
    
    # API credential operations
    def save_api_credential(self, service_name: str, credential_key: str, credential_value: str):
        """Save or update API credential"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO api_credentials 
                (service_name, credential_key, credential_value, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ''', (service_name, credential_key, credential_value))
            conn.commit()
    
    def get_api_credential(self, service_name: str, credential_key: str) -> Optional[str]:
        """Get API credential value"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT credential_value FROM api_credentials 
                WHERE service_name = ? AND credential_key = ? AND is_active = 1
            ''', (service_name, credential_key))
            row = cursor.fetchone()
            return row['credential_value'] if row else None
    
    def backup_database(self, backup_path: str) -> bool:
        """Create database backup"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            self.logger.info(f"Database backed up to {backup_path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to backup database: {e}")
            return False
    
    def restore_database(self, backup_path: str) -> bool:
        """Restore database from backup"""
        try:
            import shutil
            shutil.copy2(backup_path, self.db_path)
            self.logger.info(f"Database restored from {backup_path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to restore database: {e}")
            return False
