#!/usr/bin/env python3
"""
Multi-Platform Sales Automation Application
Main entry point for the Windows desktop application
"""

import tkinter as tk
from tkinter import messagebox
import threading
import sys
import os
import logging
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import DatabaseManager
from gui.main_window import MainWindow
from automation.scheduler import AutomationScheduler
from chatbot.whatsapp_bot import WhatsAppBot
from chatbot.telegram_bot import TelegramBot
from utils.logger import setup_logging
from config.api_config import APIConfig

class SalesAutomationApp:
    def __init__(self):
        """Initialize the main application"""
        # Setup logging
        setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize database
        self.db_manager = DatabaseManager()
        self.db_manager.initialize_database()
        
        # Initialize API configuration
        self.api_config = APIConfig()
        
        # Initialize automation components
        self.scheduler = AutomationScheduler(self.db_manager, self.api_config)
        self.whatsapp_bot = None
        self.telegram_bot = None
        
        # Initialize GUI
        self.root = tk.Tk()
        self.main_window = MainWindow(self.root, self.db_manager, self.api_config, self)
        
        self.logger.info("Sales Automation Application initialized")
    
    def start_bots(self):
        """Start chatbots in separate threads"""
        try:
            # Start WhatsApp bot if configured
            whatsapp_token = self.api_config.get_whatsapp_token()
            if whatsapp_token and whatsapp_token != "your_whatsapp_token":
                self.whatsapp_bot = WhatsAppBot(self.db_manager, self.api_config)
                whatsapp_thread = threading.Thread(target=self.whatsapp_bot.start, daemon=True)
                whatsapp_thread.start()
                self.logger.info("WhatsApp bot started")
            
            # Start Telegram bot if configured
            telegram_token = self.api_config.get_telegram_token()
            if telegram_token and telegram_token != "your_telegram_token":
                self.telegram_bot = TelegramBot(self.db_manager, self.api_config)
                telegram_thread = threading.Thread(target=self.telegram_bot.start, daemon=True)
                telegram_thread.start()
                self.logger.info("Telegram bot started")
                
        except Exception as e:
            self.logger.error(f"Error starting bots: {e}")
            messagebox.showerror("Bot Error", f"Failed to start chatbots: {e}")
    
    def start_scheduler(self):
        """Start the automation scheduler"""
        try:
            scheduler_thread = threading.Thread(target=self.scheduler.start, daemon=True)
            scheduler_thread.start()
            self.logger.info("Automation scheduler started")
        except Exception as e:
            self.logger.error(f"Error starting scheduler: {e}")
            messagebox.showerror("Scheduler Error", f"Failed to start scheduler: {e}")
    
    def run(self):
        """Run the main application"""
        try:
            # Set window properties
            self.root.title("Sales Automation Platform")
            self.root.geometry("1200x800")
            self.root.minsize(1000, 600)
            
            # Set application icon (using a simple icon)
            try:
                self.root.iconbitmap(default="assets/icon.ico")
            except:
                pass  # Ignore if icon file doesn't exist
            
            # Start background services
            self.start_bots()
            self.start_scheduler()
            
            # Handle application close
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            # Start the GUI main loop
            self.root.mainloop()
            
        except Exception as e:
            self.logger.error(f"Error running application: {e}")
            messagebox.showerror("Application Error", f"Failed to run application: {e}")
    
    def on_closing(self):
        """Handle application closing"""
        try:
            # Stop scheduler
            if self.scheduler:
                self.scheduler.stop()
            
            # Stop bots
            if self.whatsapp_bot:
                self.whatsapp_bot.stop()
            if self.telegram_bot:
                self.telegram_bot.stop()
            
            self.logger.info("Application shutting down")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")
        finally:
            self.root.destroy()

def main():
    """Main entry point"""
    try:
        app = SalesAutomationApp()
        app.run()
    except Exception as e:
        print(f"Critical error: {e}")
        messagebox.showerror("Critical Error", f"Failed to start application: {e}")

if __name__ == "__main__":
    main()
