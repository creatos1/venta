"""
Posting automation tab for the Sales Automation Platform
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
from datetime import datetime, timedelta
import json

from models import PostingSchedule

class PostingTab:
    """Posting automation management tab"""
    
    def __init__(self, parent, db_manager, api_config):
        self.parent = parent
        self.db_manager = db_manager
        self.api_config = api_config
        self.logger = logging.getLogger(__name__)
        
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        self.refresh_schedules()
    
    def setup_ui(self):
        """Setup the posting tab UI"""
        # Main notebook for different posting sections
        notebook = ttk.Notebook(self.frame)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Facebook Marketplace tab
        self.setup_facebook_tab(notebook)
        
        # WhatsApp Groups tab
        self.setup_whatsapp_tab(notebook)
        
        # Schedule Management tab
        self.setup_schedule_tab(notebook)
    
    def setup_facebook_tab(self, parent):
        """Setup Facebook Marketplace posting tab"""
        facebook_frame = ttk.Frame(parent)
        parent.add(facebook_frame, text="Facebook Marketplace")
        
        # Facebook configuration
        config_frame = ttk.LabelFrame(facebook_frame, text="Facebook Configuration")
        config_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(config_frame, text="Facebook Access Token:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.fb_token_var = tk.StringVar()
        fb_token_entry = ttk.Entry(config_frame, textvariable=self.fb_token_var, show="*", width=50)
        fb_token_entry.grid(row=0, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Button(config_frame, text="Test Connection", command=self.test_facebook_connection).grid(row=0, column=2, padx=5, pady=5)
        
        # Load existing token
        fb_token = self.api_config.get_facebook_token()
        if fb_token:
            self.fb_token_var.set(fb_token)
        
        # Posting settings
        settings_frame = ttk.LabelFrame(facebook_frame, text="Posting Settings")
        settings_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(settings_frame, text="Auto-post every:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.fb_interval_var = tk.StringVar(value="2")
        ttk.Entry(settings_frame, textvariable=self.fb_interval_var, width=10).grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        ttk.Label(settings_frame, text="hours").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        
        self.fb_enabled_var = tk.BooleanVar()
        ttk.Checkbutton(settings_frame, text="Enable Facebook auto-posting", variable=self.fb_enabled_var).grid(row=1, column=0, columnspan=3, sticky=tk.W, padx=5, pady=5)
        
        # Message template
        template_frame = ttk.LabelFrame(facebook_frame, text="Message Template")
        template_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(template_frame, text="Available variables: {product_name}, {price}, {description}, {category}").pack(anchor=tk.W, padx=5, pady=5)
        
        self.fb_template_text = tk.Text(template_frame, height=8)
        self.fb_template_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Default template
        default_template = """🔥 ¡OFERTA ESPECIAL! 🔥

📱 {product_name}
💰 Precio: ${price}
📝 {description}

✅ Producto de calidad garantizada
🚚 Envío a todo el país
💳 Aceptamos múltiples formas de pago

¡Aprovecha esta oportunidad única!
📞 Contáctanos ahora"""
        
        self.fb_template_text.insert('1.0', default_template)
        
        # Buttons
        fb_buttons = ttk.Frame(facebook_frame)
        fb_buttons.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(fb_buttons, text="Save Facebook Settings", command=self.save_facebook_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(fb_buttons, text="Test Post", command=self.test_facebook_post).pack(side=tk.LEFT, padx=5)
        
        config_frame.columnconfigure(1, weight=1)
    
    def setup_whatsapp_tab(self, parent):
        """Setup WhatsApp Groups posting tab"""
        whatsapp_frame = ttk.Frame(parent)
        parent.add(whatsapp_frame, text="WhatsApp Groups")
        
        # WhatsApp configuration
        config_frame = ttk.LabelFrame(whatsapp_frame, text="WhatsApp Business API Configuration")
        config_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(config_frame, text="WhatsApp Token:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.wa_token_var = tk.StringVar()
        wa_token_entry = ttk.Entry(config_frame, textvariable=self.wa_token_var, show="*", width=50)
        wa_token_entry.grid(row=0, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(config_frame, text="Phone Number ID:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.wa_phone_id_var = tk.StringVar()
        ttk.Entry(config_frame, textvariable=self.wa_phone_id_var, width=50).grid(row=1, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Button(config_frame, text="Test Connection", command=self.test_whatsapp_connection).grid(row=0, column=2, rowspan=2, padx=5, pady=5)
        
        # Load existing credentials
        wa_token = self.api_config.get_whatsapp_token()
        wa_phone_id = self.api_config.get_whatsapp_phone_id()
        if wa_token:
            self.wa_token_var.set(wa_token)
        if wa_phone_id:
            self.wa_phone_id_var.set(wa_phone_id)
        
        # Groups management
        groups_frame = ttk.LabelFrame(whatsapp_frame, text="Target Groups")
        groups_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Groups list
        self.groups_listbox = tk.Listbox(groups_frame, height=6)
        self.groups_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Group management buttons
        groups_buttons = ttk.Frame(groups_frame)
        groups_buttons.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        ttk.Button(groups_buttons, text="Add Group", command=self.add_whatsapp_group).pack(fill=tk.X, pady=2)
        ttk.Button(groups_buttons, text="Remove Group", command=self.remove_whatsapp_group).pack(fill=tk.X, pady=2)
        ttk.Button(groups_buttons, text="Test Group", command=self.test_whatsapp_group).pack(fill=tk.X, pady=2)
        
        # Posting settings
        wa_settings_frame = ttk.LabelFrame(whatsapp_frame, text="WhatsApp Posting Settings")
        wa_settings_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(wa_settings_frame, text="Send to groups every:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.wa_interval_var = tk.StringVar(value="4")
        ttk.Entry(wa_settings_frame, textvariable=self.wa_interval_var, width=10).grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        ttk.Label(wa_settings_frame, text="hours").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        
        self.wa_enabled_var = tk.BooleanVar()
        ttk.Checkbutton(wa_settings_frame, text="Enable WhatsApp group posting", variable=self.wa_enabled_var).grid(row=1, column=0, columnspan=3, sticky=tk.W, padx=5, pady=5)
        
        # WhatsApp message template
        wa_template_frame = ttk.LabelFrame(whatsapp_frame, text="WhatsApp Message Template")
        wa_template_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.wa_template_text = tk.Text(wa_template_frame, height=6)
        self.wa_template_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Default WhatsApp template
        wa_default_template = """🛍️ *{product_name}*

💰 *Precio: ${price}*
📝 {description}

✅ Calidad garantizada
🚚 Envío disponible
💬 Escríbenos para más info

¡No te quedes sin el tuyo!"""
        
        self.wa_template_text.insert('1.0', wa_default_template)
        
        # WhatsApp buttons
        wa_buttons = ttk.Frame(whatsapp_frame)
        wa_buttons.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(wa_buttons, text="Save WhatsApp Settings", command=self.save_whatsapp_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(wa_buttons, text="Send Test Message", command=self.test_whatsapp_post).pack(side=tk.LEFT, padx=5)
        
        config_frame.columnconfigure(1, weight=1)
        
        # Load existing groups
        self.refresh_whatsapp_groups()
    
    def setup_schedule_tab(self, parent):
        """Setup schedule management tab"""
        schedule_frame = ttk.Frame(parent)
        parent.add(schedule_frame, text="Schedule Management")
        
        # Controls frame
        controls_frame = ttk.Frame(schedule_frame)
        controls_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(controls_frame, text="Add Schedule", command=self.add_schedule).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Edit Schedule", command=self.edit_schedule).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Delete Schedule", command=self.delete_schedule).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Refresh", command=self.refresh_schedules).pack(side=tk.RIGHT, padx=5)
        
        # Schedules treeview
        columns = ("ID", "Product", "Platform", "Next Post", "Status", "Last Posted")
        self.schedules_tree = ttk.Treeview(schedule_frame, columns=columns, show="headings")
        
        # Configure columns
        for col in columns:
            self.schedules_tree.heading(col, text=col)
            self.schedules_tree.column(col, width=120)
        
        self.schedules_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbar
        schedule_scroll = ttk.Scrollbar(schedule_frame, orient=tk.VERTICAL, command=self.schedules_tree.yview)
        self.schedules_tree.configure(yscrollcommand=schedule_scroll.set)
        schedule_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    
    def test_facebook_connection(self):
        """Test Facebook API connection"""
        token = self.fb_token_var.get()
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
                messagebox.showinfo("Connection Success", f"Connected to Facebook as: {data.get('name', 'Unknown')}")
            else:
                messagebox.showerror("Connection Failed", f"Facebook API error: {response.text}")
        
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect to Facebook: {e}")
    
    def test_whatsapp_connection(self):
        """Test WhatsApp API connection"""
        token = self.wa_token_var.get()
        phone_id = self.wa_phone_id_var.get()
        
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
                messagebox.showinfo("Connection Success", "WhatsApp Business API connection successful!")
            else:
                messagebox.showerror("Connection Failed", f"WhatsApp API error: {response.text}")
        
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect to WhatsApp: {e}")
    
    def save_facebook_settings(self):
        """Save Facebook settings"""
        try:
            # Save API credentials
            self.api_config.save_facebook_token(self.fb_token_var.get())
            
            # Save other settings to database
            settings = {
                'interval': self.fb_interval_var.get(),
                'enabled': self.fb_enabled_var.get(),
                'template': self.fb_template_text.get('1.0', tk.END).strip()
            }
            
            self.db_manager.save_api_credential('facebook', 'settings', json.dumps(settings))
            messagebox.showinfo("Settings Saved", "Facebook settings saved successfully")
        
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save Facebook settings: {e}")
    
    def save_whatsapp_settings(self):
        """Save WhatsApp settings"""
        try:
            # Save API credentials
            self.api_config.save_whatsapp_token(self.wa_token_var.get())
            self.api_config.save_whatsapp_phone_id(self.wa_phone_id_var.get())
            
            # Save groups
            groups = list(self.groups_listbox.get(0, tk.END))
            
            # Save other settings
            settings = {
                'interval': self.wa_interval_var.get(),
                'enabled': self.wa_enabled_var.get(),
                'template': self.wa_template_text.get('1.0', tk.END).strip(),
                'groups': groups
            }
            
            self.db_manager.save_api_credential('whatsapp', 'settings', json.dumps(settings))
            messagebox.showinfo("Settings Saved", "WhatsApp settings saved successfully")
        
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save WhatsApp settings: {e}")
    
    def add_whatsapp_group(self):
        """Add WhatsApp group"""
        from tkinter.simpledialog import askstring
        
        group_info = askstring("Add Group", "Enter group name or ID:")
        if group_info:
            self.groups_listbox.insert(tk.END, group_info)
    
    def remove_whatsapp_group(self):
        """Remove selected WhatsApp group"""
        selection = self.groups_listbox.curselection()
        if selection:
            self.groups_listbox.delete(selection[0])
    
    def test_whatsapp_group(self):
        """Test message to selected WhatsApp group"""
        selection = self.groups_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a group to test")
            return
        
        messagebox.showinfo("Test Message", "Test message functionality will be implemented with WhatsApp API")
    
    def refresh_whatsapp_groups(self):
        """Refresh WhatsApp groups list"""
        try:
            settings_json = self.db_manager.get_api_credential('whatsapp', 'settings')
            if settings_json:
                settings = json.loads(settings_json)
                groups = settings.get('groups', [])
                
                self.groups_listbox.delete(0, tk.END)
                for group in groups:
                    self.groups_listbox.insert(tk.END, group)
        
        except Exception as e:
            self.logger.error(f"Error refreshing WhatsApp groups: {e}")
    
    def test_facebook_post(self):
        """Test Facebook post"""
        messagebox.showinfo("Test Post", "Facebook test post functionality will be implemented")
    
    def test_whatsapp_post(self):
        """Test WhatsApp message"""
        messagebox.showinfo("Test Message", "WhatsApp test message functionality will be implemented")
    
    def add_schedule(self):
        """Add new posting schedule"""
        # Create dialog for adding schedule
        self.show_schedule_dialog()
    
    def edit_schedule(self):
        """Edit selected schedule"""
        selection = self.schedules_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a schedule to edit")
            return
        
        # Get schedule ID and show dialog
        item = self.schedules_tree.item(selection[0])
        schedule_id = item['values'][0]
        self.show_schedule_dialog(schedule_id)
    
    def delete_schedule(self):
        """Delete selected schedule"""
        selection = self.schedules_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a schedule to delete")
            return
        
        item = self.schedules_tree.item(selection[0])
        schedule_id = item['values'][0]
        
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this schedule?")
        if result:
            try:
                with self.db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM posting_schedules WHERE id = ?", (schedule_id,))
                    conn.commit()
                
                self.refresh_schedules()
                messagebox.showinfo("Success", "Schedule deleted successfully")
            
            except Exception as e:
                messagebox.showerror("Delete Error", f"Failed to delete schedule: {e}")
    
    def show_schedule_dialog(self, schedule_id=None):
        """Show schedule creation/editing dialog"""
        dialog = tk.Toplevel(self.frame)
        dialog.title("Add Schedule" if not schedule_id else "Edit Schedule")
        dialog.geometry("400x300")
        dialog.transient(self.frame)
        dialog.grab_set()
        
        # Product selection
        ttk.Label(dialog, text="Product:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        product_var = tk.StringVar()
        product_combo = ttk.Combobox(dialog, textvariable=product_var, state="readonly")
        
        # Populate products
        products = self.db_manager.get_all_products(active_only=True)
        product_combo['values'] = [f"{p.id} - {p.name}" for p in products]
        product_combo.grid(row=0, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        # Platform selection
        ttk.Label(dialog, text="Platform:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        platform_var = tk.StringVar()
        platform_combo = ttk.Combobox(dialog, textvariable=platform_var, values=["facebook", "whatsapp"], state="readonly")
        platform_combo.grid(row=1, column=1, sticky=tk.W+tk.E, padx=5, pady=5)
        
        # Schedule time
        ttk.Label(dialog, text="Post every:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        interval_var = tk.StringVar(value="2")
        ttk.Entry(dialog, textvariable=interval_var, width=10).grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        ttk.Label(dialog, text="hours").grid(row=2, column=2, sticky=tk.W, padx=5, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=3, column=0, columnspan=3, pady=20)
        
        def save_schedule():
            try:
                if not product_var.get() or not platform_var.get():
                    messagebox.showwarning("Validation Error", "Please select product and platform")
                    return
                
                product_id = int(product_var.get().split(' - ')[0])
                platform = platform_var.get()
                interval_hours = int(interval_var.get() or 2)
                
                # Calculate next scheduled time
                next_time = datetime.now() + timedelta(hours=interval_hours)
                
                with self.db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO posting_schedules (product_id, platform, scheduled_time, status)
                        VALUES (?, ?, ?, 'pending')
                    ''', (product_id, platform, next_time.isoformat()))
                    conn.commit()
                
                dialog.destroy()
                self.refresh_schedules()
                messagebox.showinfo("Success", "Schedule created successfully")
            
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save schedule: {e}")
        
        ttk.Button(button_frame, text="Save", command=save_schedule).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        dialog.columnconfigure(1, weight=1)
    
    def refresh_schedules(self):
        """Refresh posting schedules"""
        try:
            # Clear existing items
            for item in self.schedules_tree.get_children():
                self.schedules_tree.delete(item)
            
            # Get schedules from database
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT ps.id, p.name, ps.platform, ps.scheduled_time, ps.status, ps.last_posted
                    FROM posting_schedules ps
                    JOIN products p ON ps.product_id = p.id
                    ORDER BY ps.scheduled_time
                ''')
                
                for row in cursor.fetchall():
                    scheduled_time = row[3]
                    last_posted = row[5]
                    
                    # Format dates
                    if scheduled_time:
                        next_post = datetime.fromisoformat(scheduled_time).strftime('%Y-%m-%d %H:%M')
                    else:
                        next_post = "Not scheduled"
                    
                    if last_posted:
                        last_post = datetime.fromisoformat(last_posted).strftime('%Y-%m-%d %H:%M')
                    else:
                        last_post = "Never"
                    
                    self.schedules_tree.insert("", tk.END, values=(
                        row[0],  # ID
                        row[1],  # Product name
                        row[2],  # Platform
                        next_post,
                        row[4],  # Status
                        last_post
                    ))
        
        except Exception as e:
            self.logger.error(f"Error refreshing schedules: {e}")
            messagebox.showerror("Error", f"Failed to refresh schedules: {e}")
