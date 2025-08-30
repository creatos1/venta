"""
Chatbot management tab for the Sales Automation Platform
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
from datetime import datetime
import json

class ChatbotTab:
    """Chatbot management and monitoring tab"""
    
    def __init__(self, parent, db_manager, api_config):
        self.parent = parent
        self.db_manager = db_manager
        self.api_config = api_config
        self.logger = logging.getLogger(__name__)
        
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        self.refresh_conversations()
    
    def setup_ui(self):
        """Setup the chatbot tab UI"""
        # Main paned window
        paned = ttk.PanedWindow(self.frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Conversations list
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)
        
        # Conversations frame
        conversations_frame = ttk.LabelFrame(left_frame, text="Active Conversations")
        conversations_frame.pack(fill=tk.BOTH, expand=True)
        
        # Conversations treeview
        self.conversations_tree = ttk.Treeview(conversations_frame, 
                                             columns=("Platform", "Customer", "Last Message", "Status"), 
                                             show="headings")
        
        self.conversations_tree.heading("Platform", text="Platform")
        self.conversations_tree.heading("Customer", text="Customer")
        self.conversations_tree.heading("Last Message", text="Last Message")
        self.conversations_tree.heading("Status", text="Status")
        
        self.conversations_tree.column("Platform", width=80)
        self.conversations_tree.column("Customer", width=120)
        self.conversations_tree.column("Last Message", width=150)
        self.conversations_tree.column("Status", width=80)
        
        self.conversations_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.conversations_tree.bind("<<TreeviewSelect>>", self.on_conversation_select)
        
        # Right panel - Chat view and controls
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=2)
        
        # Chat display
        chat_frame = ttk.LabelFrame(right_frame, text="Chat Messages")
        chat_frame.pack(fill=tk.BOTH, expand=True)
        
        # Messages display
        self.messages_text = tk.Text(chat_frame, state=tk.DISABLED, wrap=tk.WORD)
        self.messages_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Configure text tags for styling
        self.messages_text.tag_configure("customer", foreground="blue", font=("Arial", 9, "bold"))
        self.messages_text.tag_configure("bot", foreground="green", font=("Arial", 9, "bold"))
        self.messages_text.tag_configure("timestamp", foreground="gray", font=("Arial", 8))
        
        # Message input frame
        input_frame = ttk.Frame(right_frame)
        input_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(input_frame, text="Send message:").pack(anchor=tk.W)
        
        message_entry_frame = ttk.Frame(input_frame)
        message_entry_frame.pack(fill=tk.X, pady=5)
        
        self.message_var = tk.StringVar()
        message_entry = ttk.Entry(message_entry_frame, textvariable=self.message_var)
        message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        message_entry.bind("<Return>", self.send_manual_message)
        
        ttk.Button(message_entry_frame, text="Send", command=self.send_manual_message).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Bottom panel - Bot configuration and statistics
        bottom_notebook = ttk.Notebook(right_frame)
        bottom_notebook.pack(fill=tk.X, pady=(10, 0))
        
        # Bot configuration tab
        self.setup_bot_config_tab(bottom_notebook)
        
        # Statistics tab
        self.setup_statistics_tab(bottom_notebook)
    
    def setup_bot_config_tab(self, parent):
        """Setup bot configuration tab"""
        config_frame = ttk.Frame(parent)
        parent.add(config_frame, text="Bot Configuration")
        
        # Auto-responses configuration
        responses_frame = ttk.LabelFrame(config_frame, text="Automated Responses")
        responses_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Common responses
        responses_data = [
            ("greeting", "¡Hola! Gracias por contactarnos. ¿En qué puedo ayudarte hoy?"),
            ("price_query", "Tenemos excelentes precios. ¿Qué producto te interesa específicamente?"),
            ("availability", "Sí, tenemos disponibilidad. Te envío la información del producto."),
            ("shipping", "Realizamos envíos a todo el país. El costo varía según la ubicación."),
            ("payment", "Aceptamos efectivo, transferencia bancaria, tarjetas de crédito y débito."),
            ("thanks", "¡De nada! Estamos aquí para ayudarte. ¿Hay algo más en lo que pueda asistirte?")
        ]
        
        # Create treeview for responses
        self.responses_tree = ttk.Treeview(responses_frame, columns=("Trigger", "Response"), show="headings", height=6)
        self.responses_tree.heading("Trigger", text="Trigger Keywords")
        self.responses_tree.heading("Response", text="Bot Response")
        self.responses_tree.column("Trigger", width=150)
        self.responses_tree.column("Response", width=300)
        
        self.responses_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Load default responses
        for trigger, response in responses_data:
            self.responses_tree.insert("", tk.END, values=(trigger, response))
        
        # Response management buttons
        responses_buttons = ttk.Frame(responses_frame)
        responses_buttons.pack(fill=tk.X, pady=5)
        
        ttk.Button(responses_buttons, text="Add Response", command=self.add_bot_response).pack(side=tk.LEFT, padx=5)
        ttk.Button(responses_buttons, text="Edit Response", command=self.edit_bot_response).pack(side=tk.LEFT, padx=5)
        ttk.Button(responses_buttons, text="Delete Response", command=self.delete_bot_response).pack(side=tk.LEFT, padx=5)
        ttk.Button(responses_buttons, text="Save Responses", command=self.save_bot_responses).pack(side=tk.RIGHT, padx=5)
        
        # Bot settings
        settings_frame = ttk.LabelFrame(config_frame, text="Bot Settings")
        settings_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.auto_reply_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Enable automatic replies", variable=self.auto_reply_var).pack(anchor=tk.W, padx=5, pady=2)
        
        self.send_catalog_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Send product catalog automatically", variable=self.send_catalog_var).pack(anchor=tk.W, padx=5, pady=2)
        
        self.combo_suggestions_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Suggest product combos", variable=self.combo_suggestions_var).pack(anchor=tk.W, padx=5, pady=2)
        
        # Response delay
        delay_frame = ttk.Frame(settings_frame)
        delay_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(delay_frame, text="Response delay:").pack(side=tk.LEFT)
        self.delay_var = tk.StringVar(value="2")
        ttk.Entry(delay_frame, textvariable=self.delay_var, width=5).pack(side=tk.LEFT, padx=5)
        ttk.Label(delay_frame, text="seconds").pack(side=tk.LEFT)
    
    def setup_statistics_tab(self, parent):
        """Setup statistics tab"""
        stats_frame = ttk.Frame(parent)
        parent.add(stats_frame, text="Statistics")
        
        # Statistics display
        stats_text = tk.Text(stats_frame, height=8, state=tk.DISABLED)
        stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Update statistics
        self.update_statistics(stats_text)
        
        # Refresh button
        ttk.Button(stats_frame, text="Refresh Statistics", 
                  command=lambda: self.update_statistics(stats_text)).pack(pady=5)
    
    def refresh_conversations(self):
        """Refresh conversations list"""
        try:
            # Clear existing conversations
            for item in self.conversations_tree.get_children():
                self.conversations_tree.delete(item)
            
            # Get conversations from database
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT c.id, c.name, c.platform, c.last_interaction,
                           COUNT(cm.id) as message_count
                    FROM customers c
                    LEFT JOIN chat_messages cm ON c.id = cm.customer_id
                    WHERE c.last_interaction IS NOT NULL
                    GROUP BY c.id
                    ORDER BY c.last_interaction DESC
                    LIMIT 50
                ''')
                
                for row in cursor.fetchall():
                    customer_id, name, platform, last_interaction, msg_count = row
                    
                    if last_interaction:
                        last_msg_time = datetime.fromisoformat(last_interaction)
                        time_diff = datetime.now() - last_msg_time
                        
                        if time_diff.days > 0:
                            last_msg = f"{time_diff.days}d ago"
                        elif time_diff.seconds > 3600:
                            last_msg = f"{time_diff.seconds // 3600}h ago"
                        else:
                            last_msg = f"{time_diff.seconds // 60}m ago"
                    else:
                        last_msg = "Never"
                    
                    status = "Active" if msg_count > 0 else "Inactive"
                    
                    self.conversations_tree.insert("", tk.END, values=(
                        platform.title(),
                        name or "Unknown",
                        last_msg,
                        status
                    ), tags=(str(customer_id),))
        
        except Exception as e:
            self.logger.error(f"Error refreshing conversations: {e}")
            messagebox.showerror("Error", f"Failed to refresh conversations: {e}")
    
    def on_conversation_select(self, event):
        """Handle conversation selection"""
        selection = self.conversations_tree.selection()
        if selection:
            item = self.conversations_tree.item(selection[0])
            customer_id = int(item['tags'][0])
            self.load_conversation_messages(customer_id)
    
    def load_conversation_messages(self, customer_id):
        """Load messages for selected conversation"""
        try:
            self.current_customer_id = customer_id
            
            # Clear current messages
            self.messages_text.config(state=tk.NORMAL)
            self.messages_text.delete('1.0', tk.END)
            
            # Get customer info
            customer = None
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
                row = cursor.fetchone()
                if row:
                    customer = {
                        'name': row['name'],
                        'platform': row['platform'],
                        'phone': row['phone']
                    }
            
            if customer:
                self.messages_text.insert(tk.END, f"Conversation with {customer['name']} ({customer['platform']})\n", "bot")
                self.messages_text.insert(tk.END, f"Phone: {customer['phone']}\n\n", "timestamp")
            
            # Get messages
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT content, is_from_customer, timestamp
                    FROM chat_messages
                    WHERE customer_id = ?
                    ORDER BY timestamp
                ''', (customer_id,))
                
                for row in cursor.fetchall():
                    content, is_from_customer, timestamp = row
                    
                    # Format timestamp
                    if timestamp:
                        msg_time = datetime.fromisoformat(timestamp)
                        time_str = msg_time.strftime('%Y-%m-%d %H:%M:%S')
                    else:
                        time_str = "Unknown time"
                    
                    # Add message
                    sender = "Customer" if is_from_customer else "Bot"
                    tag = "customer" if is_from_customer else "bot"
                    
                    self.messages_text.insert(tk.END, f"[{time_str}] {sender}: ", tag)
                    self.messages_text.insert(tk.END, f"{content}\n\n")
            
            # Scroll to bottom
            self.messages_text.see(tk.END)
            self.messages_text.config(state=tk.DISABLED)
        
        except Exception as e:
            self.logger.error(f"Error loading conversation: {e}")
            messagebox.showerror("Error", f"Failed to load conversation: {e}")
    
    def send_manual_message(self, event=None):
        """Send manual message"""
        message = self.message_var.get().strip()
        if not message:
            return
        
        if not hasattr(self, 'current_customer_id'):
            messagebox.showwarning("No Conversation", "Please select a conversation first")
            return
        
        try:
            # Save message to database
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO chat_messages (customer_id, content, is_from_customer, timestamp)
                    VALUES (?, ?, 0, CURRENT_TIMESTAMP)
                ''', (self.current_customer_id, message))
                conn.commit()
            
            # Add to display
            self.messages_text.config(state=tk.NORMAL)
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.messages_text.insert(tk.END, f"[{current_time}] Bot: ", "bot")
            self.messages_text.insert(tk.END, f"{message}\n\n")
            self.messages_text.see(tk.END)
            self.messages_text.config(state=tk.DISABLED)
            
            # Clear input
            self.message_var.set("")
            
            # Here you would implement actual message sending via APIs
            messagebox.showinfo("Message Sent", "Message sent successfully (simulation)")
        
        except Exception as e:
            self.logger.error(f"Error sending message: {e}")
            messagebox.showerror("Error", f"Failed to send message: {e}")
    
    def add_bot_response(self):
        """Add new bot response"""
        self.show_response_dialog()
    
    def edit_bot_response(self):
        """Edit selected bot response"""
        selection = self.responses_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a response to edit")
            return
        
        item = self.responses_tree.item(selection[0])
        trigger, response = item['values']
        self.show_response_dialog(trigger, response)
    
    def delete_bot_response(self):
        """Delete selected bot response"""
        selection = self.responses_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a response to delete")
            return
        
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this response?")
        if result:
            self.responses_tree.delete(selection[0])
    
    def show_response_dialog(self, trigger="", response=""):
        """Show response creation/editing dialog"""
        dialog = tk.Toplevel(self.frame)
        dialog.title("Add Response" if not trigger else "Edit Response")
        dialog.geometry("500x300")
        dialog.transient(self.frame)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Trigger Keywords:").pack(anchor=tk.W, padx=10, pady=5)
        trigger_var = tk.StringVar(value=trigger)
        ttk.Entry(dialog, textvariable=trigger_var, width=60).pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(dialog, text="Bot Response:").pack(anchor=tk.W, padx=10, pady=5)
        response_text = tk.Text(dialog, height=8, width=60)
        response_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        response_text.insert('1.0', response)
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        
        def save_response():
            new_trigger = trigger_var.get().strip()
            new_response = response_text.get('1.0', tk.END).strip()
            
            if not new_trigger or not new_response:
                messagebox.showwarning("Validation Error", "Please enter both trigger and response")
                return
            
            # Add or update response in treeview
            if trigger:  # Edit existing
                selection = self.responses_tree.selection()
                if selection:
                    self.responses_tree.item(selection[0], values=(new_trigger, new_response))
            else:  # Add new
                self.responses_tree.insert("", tk.END, values=(new_trigger, new_response))
            
            dialog.destroy()
        
        ttk.Button(button_frame, text="Save", command=save_response).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def save_bot_responses(self):
        """Save bot responses to database"""
        try:
            responses = []
            for item in self.responses_tree.get_children():
                values = self.responses_tree.item(item)['values']
                responses.append({'trigger': values[0], 'response': values[1]})
            
            # Save to database
            settings = {
                'responses': responses,
                'auto_reply': self.auto_reply_var.get(),
                'send_catalog': self.send_catalog_var.get(),
                'combo_suggestions': self.combo_suggestions_var.get(),
                'response_delay': self.delay_var.get()
            }
            
            self.db_manager.save_api_credential('chatbot', 'settings', json.dumps(settings))
            messagebox.showinfo("Settings Saved", "Bot responses saved successfully")
        
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save bot responses: {e}")
    
    def update_statistics(self, text_widget):
        """Update chatbot statistics"""
        try:
            text_widget.config(state=tk.NORMAL)
            text_widget.delete('1.0', tk.END)
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Total conversations
                cursor.execute('SELECT COUNT(*) FROM customers WHERE last_interaction IS NOT NULL')
                total_conversations = cursor.fetchone()[0]
                
                # Messages today
                today = datetime.now().date()
                cursor.execute('''
                    SELECT COUNT(*) FROM chat_messages 
                    WHERE DATE(timestamp) = ?
                ''', (today.isoformat(),))
                messages_today = cursor.fetchone()[0]
                
                # Messages by platform
                cursor.execute('''
                    SELECT c.platform, COUNT(cm.id) as message_count
                    FROM customers c
                    JOIN chat_messages cm ON c.id = cm.customer_id
                    GROUP BY c.platform
                ''')
                platform_stats = cursor.fetchall()
                
                # Active conversations (last 24 hours)
                cursor.execute('''
                    SELECT COUNT(DISTINCT customer_id)
                    FROM chat_messages
                    WHERE timestamp >= datetime('now', '-1 day')
                ''')
                active_conversations = cursor.fetchone()[0]
            
            # Display statistics
            stats_text = f"""Chatbot Statistics

Total Conversations: {total_conversations}
Messages Today: {messages_today}
Active Conversations (24h): {active_conversations}

Messages by Platform:
"""
            
            for platform, count in platform_stats:
                stats_text += f"  • {platform.title()}: {count} messages\n"
            
            text_widget.insert('1.0', stats_text)
            text_widget.config(state=tk.DISABLED)
        
        except Exception as e:
            self.logger.error(f"Error updating statistics: {e}")
            text_widget.config(state=tk.NORMAL)
            text_widget.delete('1.0', tk.END)
            text_widget.insert('1.0', f"Error loading statistics: {e}")
            text_widget.config(state=tk.DISABLED)
