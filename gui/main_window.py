"""
Main window for the Sales Automation Platform
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging

from gui.products_tab import ProductsTab
from gui.posting_tab import PostingTab
from gui.chatbot_tab import ChatbotTab
from gui.analytics_tab import AnalyticsTab
from gui.settings_tab import SettingsTab

class MainWindow:
    """Main application window with tabbed interface"""
    
    def __init__(self, root, db_manager, api_config, app_instance):
        self.root = root
        self.db_manager = db_manager
        self.api_config = api_config
        self.app_instance = app_instance
        self.logger = logging.getLogger(__name__)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the main user interface"""
        # Configure main window
        self.root.title("Sales Automation Platform v1.0")
        self.root.geometry("1200x800")
        
        # Create main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create menu bar
        self.create_menu()
        
        # Create status bar
        self.status_bar = ttk.Frame(main_frame)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        self.status_label = ttk.Label(self.status_bar, text="Ready", relief=tk.SUNKEN)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_tabs()
    
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Import Products", command=self.import_products)
        file_menu.add_command(label="Export Data", command=self.export_data)
        file_menu.add_separator()
        file_menu.add_command(label="Backup Database", command=self.backup_database)
        file_menu.add_command(label="Restore Database", command=self.restore_database)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Test API Connections", command=self.test_api_connections)
        tools_menu.add_command(label="Clear Chat History", command=self.clear_chat_history)
        tools_menu.add_command(label="Reset Posting Schedule", command=self.reset_posting_schedule)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="User Guide", command=self.show_user_guide)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_tabs(self):
        """Create all application tabs"""
        # Products tab
        self.products_tab = ProductsTab(self.notebook, self.db_manager)
        self.notebook.add(self.products_tab.frame, text="Products")
        
        # Posting automation tab
        self.posting_tab = PostingTab(self.notebook, self.db_manager, self.api_config)
        self.notebook.add(self.posting_tab.frame, text="Auto Posting")
        
        # Chatbot tab
        self.chatbot_tab = ChatbotTab(self.notebook, self.db_manager, self.api_config)
        self.notebook.add(self.chatbot_tab.frame, text="Chatbot")
        
        # Analytics tab
        self.analytics_tab = AnalyticsTab(self.notebook, self.db_manager)
        self.notebook.add(self.analytics_tab.frame, text="Analytics")
        
        # Settings tab
        self.settings_tab = SettingsTab(self.notebook, self.db_manager, self.api_config)
        self.notebook.add(self.settings_tab.frame, text="Settings")
    
    def update_status(self, message: str):
        """Update status bar message"""
        self.status_label.config(text=message)
        self.root.update_idletasks()
    
    # Menu callbacks
    def import_products(self):
        """Import products from file"""
        from tkinter import filedialog
        import csv
        import json
        
        file_path = filedialog.askopenfilename(
            title="Import Products",
            filetypes=[("CSV files", "*.csv"), ("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            if file_path.endswith('.csv'):
                self.import_from_csv(file_path)
            elif file_path.endswith('.json'):
                self.import_from_json(file_path)
            else:
                messagebox.showerror("Error", "Unsupported file format")
        except Exception as e:
            messagebox.showerror("Import Error", f"Failed to import products: {e}")
    
    def import_from_csv(self, file_path):
        """Import products from CSV file"""
        from models import Product
        import csv
        
        count = 0
        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                product = Product(
                    name=row.get('name', ''),
                    description=row.get('description', ''),
                    price=float(row.get('price', 0)),
                    cost=float(row.get('cost', 0)),
                    stock=int(row.get('stock', 0)),
                    category=row.get('category', ''),
                    image_url=row.get('image_url', '')
                )
                self.db_manager.create_product(product)
                count += 1
        
        messagebox.showinfo("Import Complete", f"Imported {count} products successfully")
        self.products_tab.refresh_products()
    
    def import_from_json(self, file_path):
        """Import products from JSON file"""
        from models import Product
        import json
        
        count = 0
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            products = data if isinstance(data, list) else data.get('products', [])
            
            for item in products:
                product = Product(
                    name=item.get('name', ''),
                    description=item.get('description', ''),
                    price=float(item.get('price', 0)),
                    cost=float(item.get('cost', 0)),
                    stock=int(item.get('stock', 0)),
                    category=item.get('category', ''),
                    image_url=item.get('image_url', '')
                )
                self.db_manager.create_product(product)
                count += 1
        
        messagebox.showinfo("Import Complete", f"Imported {count} products successfully")
        self.products_tab.refresh_products()
    
    def export_data(self):
        """Export data to file"""
        from tkinter import filedialog
        import csv
        from datetime import datetime
        
        file_path = filedialog.asksaveasfilename(
            title="Export Data",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            products = self.db_manager.get_all_products()
            with open(file_path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['ID', 'Name', 'Description', 'Price', 'Cost', 'Stock', 'Category', 'Active'])
                
                for product in products:
                    writer.writerow([
                        product.id, product.name, product.description, product.price,
                        product.cost, product.stock, product.category, product.active
                    ])
            
            messagebox.showinfo("Export Complete", f"Data exported to {file_path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export data: {e}")
    
    def backup_database(self):
        """Backup database"""
        from tkinter import filedialog
        from datetime import datetime
        
        default_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        file_path = filedialog.asksaveasfilename(
            title="Backup Database",
            defaultextension=".db",
            initialfilename=default_name,
            filetypes=[("Database files", "*.db"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        if self.db_manager.backup_database(file_path):
            messagebox.showinfo("Backup Complete", f"Database backed up to {file_path}")
        else:
            messagebox.showerror("Backup Error", "Failed to backup database")
    
    def restore_database(self):
        """Restore database from backup"""
        from tkinter import filedialog
        
        result = messagebox.askyesno(
            "Restore Database",
            "This will replace your current database. Are you sure you want to continue?"
        )
        
        if not result:
            return
        
        file_path = filedialog.askopenfilename(
            title="Restore Database",
            filetypes=[("Database files", "*.db"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        if self.db_manager.restore_database(file_path):
            messagebox.showinfo("Restore Complete", "Database restored successfully. Please restart the application.")
        else:
            messagebox.showerror("Restore Error", "Failed to restore database")
    
    def test_api_connections(self):
        """Test API connections"""
        results = []
        
        # Test WhatsApp API
        whatsapp_token = self.api_config.get_whatsapp_token()
        if whatsapp_token and whatsapp_token != "your_whatsapp_token":
            # Test WhatsApp connection
            results.append("WhatsApp API: Configured")
        else:
            results.append("WhatsApp API: Not configured")
        
        # Test Telegram API
        telegram_token = self.api_config.get_telegram_token()
        if telegram_token and telegram_token != "your_telegram_token":
            results.append("Telegram API: Configured")
        else:
            results.append("Telegram API: Not configured")
        
        # Test Facebook API
        facebook_token = self.api_config.get_facebook_token()
        if facebook_token and facebook_token != "your_facebook_token":
            results.append("Facebook API: Configured")
        else:
            results.append("Facebook API: Not configured")
        
        messagebox.showinfo("API Connection Test", "\n".join(results))
    
    def clear_chat_history(self):
        """Clear chat history"""
        result = messagebox.askyesno(
            "Clear Chat History",
            "Are you sure you want to clear all chat history? This cannot be undone."
        )
        
        if result:
            try:
                with self.db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute('DELETE FROM chat_messages')
                    conn.commit()
                messagebox.showinfo("Success", "Chat history cleared successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear chat history: {e}")
    
    def reset_posting_schedule(self):
        """Reset posting schedule"""
        result = messagebox.askyesno(
            "Reset Posting Schedule",
            "Are you sure you want to reset all posting schedules?"
        )
        
        if result:
            try:
                with self.db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE posting_schedules SET status='pending', last_posted=NULL")
                    conn.commit()
                messagebox.showinfo("Success", "Posting schedule reset successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to reset posting schedule: {e}")
    
    def show_user_guide(self):
        """Show user guide"""
        guide_text = """
Sales Automation Platform - User Guide

1. PRODUCTS TAB
   - Add, edit, and manage your product catalog
   - Set prices, stock levels, and categories
   - Upload product images

2. AUTO POSTING TAB
   - Schedule automatic posting to Facebook Marketplace
   - Configure WhatsApp group messaging
   - Set posting intervals and templates

3. CHATBOT TAB
   - Monitor customer conversations
   - Configure automated responses
   - View chat history and statistics

4. ANALYTICS TAB
   - View sales performance charts
   - Track revenue and profit margins
   - Analyze best-selling products

5. SETTINGS TAB
   - Configure API credentials
   - Set up combo rules
   - Manage automation preferences

For detailed instructions, please refer to the documentation.
        """
        
        # Create a new window for the guide
        guide_window = tk.Toplevel(self.root)
        guide_window.title("User Guide")
        guide_window.geometry("600x500")
        
        text_widget = tk.Text(guide_window, wrap=tk.WORD, padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, guide_text)
        text_widget.config(state=tk.DISABLED)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(guide_window)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=text_widget.yview)
    
    def show_about(self):
        """Show about dialog"""
        about_text = """Sales Automation Platform v1.0

A comprehensive solution for automating product sales across multiple platforms.

Features:
• Automated posting to Facebook Marketplace and WhatsApp
• Intelligent chatbot for customer service
• Dynamic combo suggestions
• Sales analytics and reporting
• Local database storage

Developed with Python, Tkinter, and SQLite.

© 2025 Sales Automation Platform"""
        
        messagebox.showinfo("About", about_text)
