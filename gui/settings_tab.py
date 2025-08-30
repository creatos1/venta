"""
Settings and configuration tab for the Sales Automation Platform
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import logging
import json
from datetime import datetime

from models import ComboRule

class SettingsTab:
    """Settings and configuration management tab"""
    
    def __init__(self, parent, db_manager, api_config):
        self.parent = parent
        self.db_manager = db_manager
        self.api_config = api_config
        self.logger = logging.getLogger(__name__)
        
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        """Setup the settings tab UI"""
        # Main notebook for different settings sections
        notebook = ttk.Notebook(self.frame)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # API Configuration tab
        self.setup_api_tab(notebook)
        
        # Combo Rules tab
        self.setup_combo_rules_tab(notebook)
        
        # General Settings tab
        self.setup_general_tab(notebook)
        
        # Backup & Restore tab
        self.setup_backup_tab(notebook)
    
    def setup_api_tab(self, parent):
        """Setup API configuration tab"""
        api_frame = ttk.Frame(parent)
        parent.add(api_frame, text="API Configuration")
        
        # WhatsApp Business API
        whatsapp_frame = ttk.LabelFrame(api_frame, text="WhatsApp Business API")
        whatsapp_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(whatsapp_frame, text="Access Token:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.wa_token_var = tk.StringVar()
        wa_token_entry = ttk.Entry(whatsapp_frame, textvariable=self.wa_token_var, show="*", width=60)
        wa_token_entry.grid(row=0, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(whatsapp_frame, text="Phone Number ID:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.wa_phone_id_var = tk.StringVar()
        ttk.Entry(whatsapp_frame, textvariable=self.wa_phone_id_var, width=60).grid(row=1, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(whatsapp_frame, text="Webhook Verify Token:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.wa_verify_token_var = tk.StringVar()
        ttk.Entry(whatsapp_frame, textvariable=self.wa_verify_token_var, width=60).grid(row=2, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Button(whatsapp_frame, text="Test WhatsApp Connection", 
                  command=self.test_whatsapp_api).grid(row=3, column=1, sticky=tk.W, padx=5, pady=10)
        
        whatsapp_frame.columnconfigure(1, weight=1)
        
        # Telegram Bot API
        telegram_frame = ttk.LabelFrame(api_frame, text="Telegram Bot API")
        telegram_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(telegram_frame, text="Bot Token:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.tg_token_var = tk.StringVar()
        tg_token_entry = ttk.Entry(telegram_frame, textvariable=self.tg_token_var, show="*", width=60)
        tg_token_entry.grid(row=0, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(telegram_frame, text="Bot Username:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.tg_username_var = tk.StringVar()
        ttk.Entry(telegram_frame, textvariable=self.tg_username_var, width=60).grid(row=1, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Button(telegram_frame, text="Test Telegram Connection", 
                  command=self.test_telegram_api).grid(row=2, column=1, sticky=tk.W, padx=5, pady=10)
        
        telegram_frame.columnconfigure(1, weight=1)
        
        # Facebook Graph API
        facebook_frame = ttk.LabelFrame(api_frame, text="Facebook Graph API")
        facebook_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(facebook_frame, text="Access Token:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.fb_token_var = tk.StringVar()
        fb_token_entry = ttk.Entry(facebook_frame, textvariable=self.fb_token_var, show="*", width=60)
        fb_token_entry.grid(row=0, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(facebook_frame, text="Page ID:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.fb_page_id_var = tk.StringVar()
        ttk.Entry(facebook_frame, textvariable=self.fb_page_id_var, width=60).grid(row=1, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Button(facebook_frame, text="Test Facebook Connection", 
                  command=self.test_facebook_api).grid(row=2, column=1, sticky=tk.W, padx=5, pady=10)
        
        facebook_frame.columnconfigure(1, weight=1)
        
        # Save API settings button
        api_buttons = ttk.Frame(api_frame)
        api_buttons.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(api_buttons, text="Save API Settings", command=self.save_api_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(api_buttons, text="Load Default Settings", command=self.load_default_api_settings).pack(side=tk.LEFT, padx=5)
    
    def setup_combo_rules_tab(self, parent):
        """Setup combo rules management tab"""
        combo_frame = ttk.Frame(parent)
        parent.add(combo_frame, text="Combo Rules")
        
        # Controls frame
        controls_frame = ttk.Frame(combo_frame)
        controls_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(controls_frame, text="Add Combo Rule", command=self.add_combo_rule).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Edit Selected", command=self.edit_combo_rule).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Delete Selected", command=self.delete_combo_rule).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Refresh", command=self.refresh_combo_rules).pack(side=tk.RIGHT, padx=5)
        
        # Combo rules treeview
        columns = ("ID", "Rule Name", "Trigger Product", "Suggested Product", "Discount %", "Active")
        self.combo_tree = ttk.Treeview(combo_frame, columns=columns, show="headings")
        
        # Configure columns
        for col in columns:
            self.combo_tree.heading(col, text=col)
            if col == "ID":
                self.combo_tree.column(col, width=50)
            elif col == "Discount %":
                self.combo_tree.column(col, width=80)
            elif col == "Active":
                self.combo_tree.column(col, width=60)
            else:
                self.combo_tree.column(col, width=150)
        
        self.combo_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbar
        combo_scroll = ttk.Scrollbar(combo_frame, orient=tk.VERTICAL, command=self.combo_tree.yview)
        self.combo_tree.configure(yscrollcommand=combo_scroll.set)
        combo_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load combo rules
        self.refresh_combo_rules()
    
    def setup_general_tab(self, parent):
        """Setup general settings tab"""
        general_frame = ttk.Frame(parent)
        parent.add(general_frame, text="General Settings")
        
        # Application Settings
        app_frame = ttk.LabelFrame(general_frame, text="Application Settings")
        app_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.auto_start_bots_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(app_frame, text="Auto-start chatbots on application startup", 
                       variable=self.auto_start_bots_var).pack(anchor=tk.W, padx=10, pady=5)
        
        self.enable_logging_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(app_frame, text="Enable detailed logging", 
                       variable=self.enable_logging_var).pack(anchor=tk.W, padx=10, pady=5)
        
        self.auto_backup_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(app_frame, text="Enable automatic daily backup", 
                       variable=self.auto_backup_var).pack(anchor=tk.W, padx=10, pady=5)
        
        # Notification Settings
        notif_frame = ttk.LabelFrame(general_frame, text="Notification Settings")
        notif_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.notify_new_message_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(notif_frame, text="Show notifications for new messages", 
                       variable=self.notify_new_message_var).pack(anchor=tk.W, padx=10, pady=5)
        
        self.notify_new_sale_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(notif_frame, text="Show notifications for new sales", 
                       variable=self.notify_new_sale_var).pack(anchor=tk.W, padx=10, pady=5)
        
        self.notify_posting_errors_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(notif_frame, text="Show notifications for posting errors", 
                       variable=self.notify_posting_errors_var).pack(anchor=tk.W, padx=10, pady=5)
        
        # Performance Settings
        perf_frame = ttk.LabelFrame(general_frame, text="Performance Settings")
        perf_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(perf_frame, text="Message polling interval (seconds):").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        self.polling_interval_var = tk.StringVar(value="5")
        ttk.Entry(perf_frame, textvariable=self.polling_interval_var, width=10).grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(perf_frame, text="Max concurrent API requests:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        self.max_requests_var = tk.StringVar(value="10")
        ttk.Entry(perf_frame, textvariable=self.max_requests_var, width=10).grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Save general settings button
        general_buttons = ttk.Frame(general_frame)
        general_buttons.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(general_buttons, text="Save General Settings", command=self.save_general_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(general_buttons, text="Reset to Defaults", command=self.reset_general_settings).pack(side=tk.LEFT, padx=5)
    
    def setup_backup_tab(self, parent):
        """Setup backup and restore tab"""
        backup_frame = ttk.Frame(parent)
        parent.add(backup_frame, text="Backup & Restore")
        
        # Database Backup
        db_backup_frame = ttk.LabelFrame(backup_frame, text="Database Backup")
        db_backup_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(db_backup_frame, text="Create a backup of your database and settings").pack(anchor=tk.W, padx=10, pady=5)
        
        backup_buttons = ttk.Frame(db_backup_frame)
        backup_buttons.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(backup_buttons, text="Create Backup", command=self.create_backup).pack(side=tk.LEFT, padx=5)
        ttk.Button(backup_buttons, text="Schedule Auto Backup", command=self.schedule_auto_backup).pack(side=tk.LEFT, padx=5)
        
        # Database Restore
        db_restore_frame = ttk.LabelFrame(backup_frame, text="Database Restore")
        db_restore_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(db_restore_frame, text="Restore database from a backup file").pack(anchor=tk.W, padx=10, pady=5)
        
        restore_buttons = ttk.Frame(db_restore_frame)
        restore_buttons.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(restore_buttons, text="Restore from Backup", command=self.restore_backup).pack(side=tk.LEFT, padx=5)
        ttk.Button(restore_buttons, text="Browse Backups", command=self.browse_backups).pack(side=tk.LEFT, padx=5)
        
        # Data Export/Import
        data_frame = ttk.LabelFrame(backup_frame, text="Data Export/Import")
        data_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(data_frame, text="Export/Import specific data types").pack(anchor=tk.W, padx=10, pady=5)
        
        data_buttons = ttk.Frame(data_frame)
        data_buttons.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(data_buttons, text="Export Products", command=self.export_products).pack(side=tk.LEFT, padx=5)
        ttk.Button(data_buttons, text="Export Sales", command=self.export_sales).pack(side=tk.LEFT, padx=5)
        ttk.Button(data_buttons, text="Import Products", command=self.import_products).pack(side=tk.LEFT, padx=5)
        
        # System Info
        info_frame = ttk.LabelFrame(backup_frame, text="System Information")
        info_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.info_text = tk.Text(info_frame, height=8, state=tk.DISABLED)
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Button(info_frame, text="Refresh System Info", command=self.refresh_system_info).pack(pady=5)
        
        self.refresh_system_info()
    
    def load_settings(self):
        """Load all settings from database and configuration"""
        try:
            # Load API credentials
            self.wa_token_var.set(self.api_config.get_whatsapp_token() or "")
            self.wa_phone_id_var.set(self.api_config.get_whatsapp_phone_id() or "")
            self.wa_verify_token_var.set(self.api_config.get_whatsapp_verify_token() or "")
            
            self.tg_token_var.set(self.api_config.get_telegram_token() or "")
            self.tg_username_var.set(self.api_config.get_telegram_username() or "")
            
            self.fb_token_var.set(self.api_config.get_facebook_token() or "")
            self.fb_page_id_var.set(self.api_config.get_facebook_page_id() or "")
            
            # Load general settings
            general_settings = self.db_manager.get_api_credential('app', 'general_settings')
            if general_settings:
                settings = json.loads(general_settings)
                self.auto_start_bots_var.set(settings.get('auto_start_bots', True))
                self.enable_logging_var.set(settings.get('enable_logging', True))
                self.auto_backup_var.set(settings.get('auto_backup', False))
                self.notify_new_message_var.set(settings.get('notify_new_message', True))
                self.notify_new_sale_var.set(settings.get('notify_new_sale', True))
                self.notify_posting_errors_var.set(settings.get('notify_posting_errors', True))
                self.polling_interval_var.set(str(settings.get('polling_interval', 5)))
                self.max_requests_var.set(str(settings.get('max_requests', 10)))
            
        except Exception as e:
            self.logger.error(f"Error loading settings: {e}")
    
    def save_api_settings(self):
        """Save API credentials"""
        try:
            # Save WhatsApp settings
            self.api_config.save_whatsapp_token(self.wa_token_var.get())
            self.api_config.save_whatsapp_phone_id(self.wa_phone_id_var.get())
            self.api_config.save_whatsapp_verify_token(self.wa_verify_token_var.get())
            
            # Save Telegram settings
            self.api_config.save_telegram_token(self.tg_token_var.get())
            self.api_config.save_telegram_username(self.tg_username_var.get())
            
            # Save Facebook settings
            self.api_config.save_facebook_token(self.fb_token_var.get())
            self.api_config.save_facebook_page_id(self.fb_page_id_var.get())
            
            messagebox.showinfo("Settings Saved", "API settings saved successfully")
            
        except Exception as e:
            self.logger.error(f"Error saving API settings: {e}")
            messagebox.showerror("Save Error", f"Failed to save API settings: {e}")
    
    def save_general_settings(self):
        """Save general application settings"""
        try:
            settings = {
                'auto_start_bots': self.auto_start_bots_var.get(),
                'enable_logging': self.enable_logging_var.get(),
                'auto_backup': self.auto_backup_var.get(),
                'notify_new_message': self.notify_new_message_var.get(),
                'notify_new_sale': self.notify_new_sale_var.get(),
                'notify_posting_errors': self.notify_posting_errors_var.get(),
                'polling_interval': int(self.polling_interval_var.get() or 5),
                'max_requests': int(self.max_requests_var.get() or 10)
            }
            
            self.db_manager.save_api_credential('app', 'general_settings', json.dumps(settings))
            messagebox.showinfo("Settings Saved", "General settings saved successfully")
            
        except Exception as e:
            self.logger.error(f"Error saving general settings: {e}")
            messagebox.showerror("Save Error", f"Failed to save general settings: {e}")
    
    def test_whatsapp_api(self):
        """Test WhatsApp API connection"""
        token = self.wa_token_var.get().strip()
        phone_id = self.wa_phone_id_var.get().strip()
        
        if not token or not phone_id:
            messagebox.showwarning("Missing Credentials", "Please enter WhatsApp token and phone number ID")
            return
        
        try:
            import requests
            
            # Test WhatsApp Business API
            url = f"https://graph.facebook.com/v18.0/{phone_id}"
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                messagebox.showinfo("Connection Success", 
                                  f"WhatsApp API connection successful!\nPhone: {data.get('display_phone_number', 'Unknown')}")
            else:
                messagebox.showerror("Connection Failed", f"WhatsApp API error: {response.text}")
        
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect to WhatsApp API: {e}")
    
    def test_telegram_api(self):
        """Test Telegram Bot API connection"""
        token = self.tg_token_var.get().strip()
        
        if not token:
            messagebox.showwarning("Missing Token", "Please enter Telegram bot token")
            return
        
        try:
            import requests
            
            # Test Telegram Bot API
            url = f"https://api.telegram.org/bot{token}/getMe"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    bot_info = data.get('result', {})
                    messagebox.showinfo("Connection Success", 
                                      f"Telegram API connection successful!\nBot: @{bot_info.get('username', 'Unknown')}")
                else:
                    messagebox.showerror("Connection Failed", f"Telegram API error: {data.get('description', 'Unknown error')}")
            else:
                messagebox.showerror("Connection Failed", f"HTTP {response.status_code}: {response.text}")
        
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect to Telegram API: {e}")
    
    def test_facebook_api(self):
        """Test Facebook Graph API connection"""
        token = self.fb_token_var.get().strip()
        
        if not token:
            messagebox.showwarning("Missing Token", "Please enter Facebook access token")
            return
        
        try:
            import requests
            
            # Test Facebook Graph API
            url = f"https://graph.facebook.com/me?access_token={token}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                messagebox.showinfo("Connection Success", 
                                  f"Facebook API connection successful!\nUser: {data.get('name', 'Unknown')}")
            else:
                messagebox.showerror("Connection Failed", f"Facebook API error: {response.text}")
        
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect to Facebook API: {e}")
    
    def load_default_api_settings(self):
        """Load default API settings"""
        result = messagebox.askyesno("Load Defaults", 
                                   "This will reset all API settings to defaults. Continue?")
        if result:
            self.wa_token_var.set("")
            self.wa_phone_id_var.set("")
            self.wa_verify_token_var.set("")
            self.tg_token_var.set("")
            self.tg_username_var.set("")
            self.fb_token_var.set("")
            self.fb_page_id_var.set("")
    
    def reset_general_settings(self):
        """Reset general settings to defaults"""
        result = messagebox.askyesno("Reset Settings", 
                                   "This will reset all general settings to defaults. Continue?")
        if result:
            self.auto_start_bots_var.set(True)
            self.enable_logging_var.set(True)
            self.auto_backup_var.set(False)
            self.notify_new_message_var.set(True)
            self.notify_new_sale_var.set(True)
            self.notify_posting_errors_var.set(True)
            self.polling_interval_var.set("5")
            self.max_requests_var.set("10")
    
    def refresh_combo_rules(self):
        """Refresh combo rules list"""
        try:
            # Clear existing items
            for item in self.combo_tree.get_children():
                self.combo_tree.delete(item)
            
            # Get combo rules from database
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT cr.id, cr.rule_name, p1.name as trigger_product, 
                           p2.name as suggested_product, cr.discount_percentage, cr.active
                    FROM combo_rules cr
                    JOIN products p1 ON cr.trigger_product_id = p1.id
                    JOIN products p2 ON cr.suggested_product_id = p2.id
                    ORDER BY cr.rule_name
                ''')
                
                for row in cursor.fetchall():
                    active_status = "Yes" if row[5] else "No"
                    self.combo_tree.insert("", tk.END, values=(
                        row[0],  # ID
                        row[1],  # Rule name
                        row[2],  # Trigger product
                        row[3],  # Suggested product
                        f"{row[4]}%",  # Discount
                        active_status
                    ))
        
        except Exception as e:
            self.logger.error(f"Error refreshing combo rules: {e}")
            messagebox.showerror("Error", f"Failed to refresh combo rules: {e}")
    
    def add_combo_rule(self):
        """Add new combo rule"""
        self.show_combo_rule_dialog()
    
    def edit_combo_rule(self):
        """Edit selected combo rule"""
        selection = self.combo_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a combo rule to edit")
            return
        
        item = self.combo_tree.item(selection[0])
        rule_id = item['values'][0]
        self.show_combo_rule_dialog(rule_id)
    
    def delete_combo_rule(self):
        """Delete selected combo rule"""
        selection = self.combo_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a combo rule to delete")
            return
        
        item = self.combo_tree.item(selection[0])
        rule_id = item['values'][0]
        rule_name = item['values'][1]
        
        result = messagebox.askyesno("Confirm Delete", 
                                   f"Are you sure you want to delete the combo rule '{rule_name}'?")
        if result:
            try:
                with self.db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM combo_rules WHERE id = ?", (rule_id,))
                    conn.commit()
                
                self.refresh_combo_rules()
                messagebox.showinfo("Success", "Combo rule deleted successfully")
            
            except Exception as e:
                messagebox.showerror("Delete Error", f"Failed to delete combo rule: {e}")
    
    def show_combo_rule_dialog(self, rule_id=None):
        """Show combo rule creation/editing dialog"""
        dialog = tk.Toplevel(self.frame)
        dialog.title("Add Combo Rule" if not rule_id else "Edit Combo Rule")
        dialog.geometry("500x350")
        dialog.transient(self.frame)
        dialog.grab_set()
        
        # Rule name
        ttk.Label(dialog, text="Rule Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        rule_name_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=rule_name_var, width=40).grid(row=0, column=1, sticky=tk.W+tk.E, padx=10, pady=5)
        
        # Trigger product
        ttk.Label(dialog, text="Trigger Product:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        trigger_var = tk.StringVar()
        trigger_combo = ttk.Combobox(dialog, textvariable=trigger_var, state="readonly", width=37)
        trigger_combo.grid(row=1, column=1, sticky=tk.W+tk.E, padx=10, pady=5)
        
        # Suggested product
        ttk.Label(dialog, text="Suggested Product:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        suggested_var = tk.StringVar()
        suggested_combo = ttk.Combobox(dialog, textvariable=suggested_var, state="readonly", width=37)
        suggested_combo.grid(row=2, column=1, sticky=tk.W+tk.E, padx=10, pady=5)
        
        # Populate product combos
        products = self.db_manager.get_all_products(active_only=True)
        product_options = [f"{p.id} - {p.name}" for p in products]
        trigger_combo['values'] = product_options
        suggested_combo['values'] = product_options
        
        # Discount percentage
        ttk.Label(dialog, text="Discount Percentage:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        discount_var = tk.StringVar(value="0")
        ttk.Entry(dialog, textvariable=discount_var, width=20).grid(row=3, column=1, sticky=tk.W, padx=10, pady=5)
        
        # Active checkbox
        active_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(dialog, text="Active", variable=active_var).grid(row=4, column=1, sticky=tk.W, padx=10, pady=5)
        
        # Load existing data if editing
        if rule_id:
            try:
                with self.db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute('SELECT * FROM combo_rules WHERE id = ?', (rule_id,))
                    rule = cursor.fetchone()
                    if rule:
                        rule_name_var.set(rule['rule_name'])
                        
                        # Find and set trigger product
                        for option in product_options:
                            if option.startswith(f"{rule['trigger_product_id']} -"):
                                trigger_var.set(option)
                                break
                        
                        # Find and set suggested product
                        for option in product_options:
                            if option.startswith(f"{rule['suggested_product_id']} -"):
                                suggested_var.set(option)
                                break
                        
                        discount_var.set(str(rule['discount_percentage']))
                        active_var.set(bool(rule['active']))
            except Exception as e:
                messagebox.showerror("Load Error", f"Failed to load combo rule: {e}")
                dialog.destroy()
                return
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        def save_combo_rule():
            try:
                if not rule_name_var.get() or not trigger_var.get() or not suggested_var.get():
                    messagebox.showwarning("Validation Error", "Please fill all required fields")
                    return
                
                # Extract product IDs
                trigger_id = int(trigger_var.get().split(' - ')[0])
                suggested_id = int(suggested_var.get().split(' - ')[0])
                
                if trigger_id == suggested_id:
                    messagebox.showwarning("Validation Error", "Trigger and suggested products cannot be the same")
                    return
                
                try:
                    discount = float(discount_var.get() or 0)
                    if discount < 0 or discount > 100:
                        messagebox.showwarning("Validation Error", "Discount must be between 0 and 100")
                        return
                except ValueError:
                    messagebox.showwarning("Validation Error", "Invalid discount percentage")
                    return
                
                with self.db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    
                    if rule_id:
                        # Update existing rule
                        cursor.execute('''
                            UPDATE combo_rules 
                            SET rule_name=?, trigger_product_id=?, suggested_product_id=?, 
                                discount_percentage=?, active=?
                            WHERE id=?
                        ''', (rule_name_var.get(), trigger_id, suggested_id, discount, 
                              active_var.get(), rule_id))
                    else:
                        # Create new rule
                        cursor.execute('''
                            INSERT INTO combo_rules (rule_name, trigger_product_id, suggested_product_id, 
                                                    discount_percentage, active)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (rule_name_var.get(), trigger_id, suggested_id, discount, active_var.get()))
                    
                    conn.commit()
                
                dialog.destroy()
                self.refresh_combo_rules()
                messagebox.showinfo("Success", "Combo rule saved successfully")
            
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save combo rule: {e}")
        
        ttk.Button(button_frame, text="Save", command=save_combo_rule).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        dialog.columnconfigure(1, weight=1)
    
    def create_backup(self):
        """Create database backup"""
        from datetime import datetime
        
        default_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        file_path = filedialog.asksaveasfilename(
            title="Create Backup",
            defaultextension=".db",
            initialvalue=default_name,
            filetypes=[("Database files", "*.db"), ("All files", "*.*")]
        )
        
        if file_path:
            if self.db_manager.backup_database(file_path):
                messagebox.showinfo("Backup Complete", f"Database backed up successfully to {file_path}")
            else:
                messagebox.showerror("Backup Error", "Failed to create backup")
    
    def restore_backup(self):
        """Restore database from backup"""
        result = messagebox.askyesno("Restore Database", 
                                   "This will replace your current database. Are you sure?")
        if not result:
            return
        
        file_path = filedialog.askopenfilename(
            title="Select Backup File",
            filetypes=[("Database files", "*.db"), ("All files", "*.*")]
        )
        
        if file_path:
            if self.db_manager.restore_database(file_path):
                messagebox.showinfo("Restore Complete", 
                                  "Database restored successfully. Please restart the application.")
            else:
                messagebox.showerror("Restore Error", "Failed to restore database")
    
    def schedule_auto_backup(self):
        """Schedule automatic backup"""
        messagebox.showinfo("Auto Backup", "Automatic backup scheduling will be implemented in future updates")
    
    def browse_backups(self):
        """Browse backup directory"""
        import os
        import subprocess
        
        backup_dir = os.path.join(os.getcwd(), "backups")
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
        
        try:
            subprocess.Popen(f'explorer "{backup_dir}"')
        except:
            messagebox.showinfo("Backup Directory", f"Backup directory: {backup_dir}")
    
    def export_products(self):
        """Export products to CSV"""
        messagebox.showinfo("Export Products", "Product export functionality is available in the main menu")
    
    def export_sales(self):
        """Export sales data"""
        messagebox.showinfo("Export Sales", "Sales export functionality is available in the Analytics tab")
    
    def import_products(self):
        """Import products from CSV"""
        messagebox.showinfo("Import Products", "Product import functionality is available in the main menu")
    
    def refresh_system_info(self):
        """Refresh system information"""
        try:
            import os
            import platform
            import sqlite3
            
            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete('1.0', tk.END)
            
            # System info
            info = f"""System Information (Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')})

Operating System: {platform.system()} {platform.release()}
Python Version: {platform.python_version()}
Application Directory: {os.getcwd()}

Database Information:
Database File: {self.db_manager.db_path}
Database Size: {os.path.getsize(self.db_manager.db_path) / 1024:.1f} KB

Table Statistics:
"""
            
            # Get table counts
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                tables = ['products', 'sales', 'customers', 'combo_rules', 'posting_schedules', 'chat_messages']
                for table in tables:
                    try:
                        cursor.execute(f'SELECT COUNT(*) FROM {table}')
                        count = cursor.fetchone()[0]
                        info += f"  {table.title()}: {count} records\n"
                    except:
                        info += f"  {table.title()}: Error reading table\n"
            
            # Application status
            info += f"\nApplication Status:\n"
            info += f"  Logging Enabled: {self.enable_logging_var.get()}\n"
            info += f"  Auto Backup: {self.auto_backup_var.get()}\n"
            info += f"  Auto Start Bots: {self.auto_start_bots_var.get()}\n"
            
            self.info_text.insert('1.0', info)
            self.info_text.config(state=tk.DISABLED)
            
        except Exception as e:
            self.logger.error(f"Error refreshing system info: {e}")
            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete('1.0', tk.END)
            self.info_text.insert('1.0', f"Error loading system information: {e}")
            self.info_text.config(state=tk.DISABLED)
