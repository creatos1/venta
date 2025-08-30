"""
Automation scheduler for the Sales Automation Platform
Handles scheduled tasks like posting, messaging, and maintenance
"""

import threading
import time
import logging
import schedule
from datetime import datetime, timedelta
from typing import Dict, Any

class AutomationScheduler:
    """Central scheduler for all automation tasks"""
    
    def __init__(self, db_manager, api_config):
        self.db_manager = db_manager
        self.api_config = api_config
        self.logger = logging.getLogger(__name__)
        
        self.running = False
        self.scheduler_thread = None
        
        # Initialize automation modules
        self.facebook_poster = None
        self.whatsapp_sender = None
        
        self.setup_scheduled_jobs()
    
    def setup_scheduled_jobs(self):
        """Setup all scheduled jobs"""
        try:
            # Facebook posting - check every 30 minutes
            schedule.every(30).minutes.do(self.run_facebook_posting)
            
            # WhatsApp messaging - check every 15 minutes
            schedule.every(15).minutes.do(self.run_whatsapp_messaging)
            
            # Combo suggestions - check every hour
            schedule.every().hour.do(self.run_combo_suggestions)
            
            # Database cleanup - daily at 2 AM
            schedule.every().day.at("02:00").do(self.run_database_cleanup)
            
            # Analytics update - every 4 hours
            schedule.every(4).hours.do(self.update_analytics)
            
            # System health check - every 6 hours
            schedule.every(6).hours.do(self.system_health_check)
            
            self.logger.info("Scheduled jobs configured successfully")
            
        except Exception as e:
            self.logger.error(f"Error setting up scheduled jobs: {e}")
    
    def start(self):
        """Start the scheduler"""
        try:
            if self.running:
                self.logger.warning("Scheduler is already running")
                return
            
            self.running = True
            self.logger.info("Starting automation scheduler")
            
            # Initialize automation modules
            self.initialize_modules()
            
            # Run scheduler loop
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
        except Exception as e:
            self.logger.error(f"Error in scheduler main loop: {e}")
        finally:
            self.running = False
            self.logger.info("Automation scheduler stopped")
    
    def stop(self):
        """Stop the scheduler"""
        self.running = False
        self.logger.info("Stopping automation scheduler")
        
        # Clean up modules
        try:
            if self.facebook_poster:
                self.facebook_poster.close()
            if self.whatsapp_sender:
                pass  # WhatsApp sender doesn't need cleanup
        except Exception as e:
            self.logger.error(f"Error cleaning up scheduler modules: {e}")
    
    def initialize_modules(self):
        """Initialize automation modules"""
        try:
            # Initialize Facebook poster
            try:
                from automation.facebook_poster import FacebookPoster
                self.facebook_poster = FacebookPoster(self.db_manager, self.api_config)
                self.logger.info("Facebook poster initialized")
            except Exception as e:
                self.logger.warning(f"Could not initialize Facebook poster: {e}")
            
            # Initialize WhatsApp sender
            try:
                from automation.whatsapp_sender import WhatsAppSender
                self.whatsapp_sender = WhatsAppSender(self.db_manager, self.api_config)
                self.logger.info("WhatsApp sender initialized")
            except Exception as e:
                self.logger.warning(f"Could not initialize WhatsApp sender: {e}")
                
        except Exception as e:
            self.logger.error(f"Error initializing scheduler modules: {e}")
    
    def run_facebook_posting(self):
        """Run Facebook posting automation"""
        try:
            if not self.facebook_poster:
                return
            
            self.logger.info("Running Facebook posting automation")
            
            # Check for scheduled Facebook posts
            current_time = datetime.now()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT COUNT(*) FROM posting_schedules 
                    WHERE platform = 'facebook' 
                    AND status = 'pending' 
                    AND scheduled_time <= ?
                ''', (current_time.isoformat(),))
                
                pending_count = cursor.fetchone()[0]
            
            if pending_count > 0:
                self.logger.info(f"Found {pending_count} pending Facebook posts")
                success = self.facebook_poster.post_scheduled_products()
                
                if success:
                    self.logger.info("Facebook posting completed successfully")
                else:
                    self.logger.warning("Facebook posting completed with some failures")
            else:
                self.logger.debug("No Facebook posts scheduled for now")
                
        except Exception as e:
            self.logger.error(f"Error in Facebook posting automation: {e}")
    
    def run_whatsapp_messaging(self):
        """Run WhatsApp messaging automation"""
        try:
            if not self.whatsapp_sender:
                return
            
            self.logger.info("Running WhatsApp messaging automation")
            
            # Check for scheduled WhatsApp messages
            current_time = datetime.now()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT COUNT(*) FROM posting_schedules 
                    WHERE platform = 'whatsapp' 
                    AND status = 'pending' 
                    AND scheduled_time <= ?
                ''', (current_time.isoformat(),))
                
                pending_count = cursor.fetchone()[0]
            
            if pending_count > 0:
                self.logger.info(f"Found {pending_count} pending WhatsApp messages")
                success = self.whatsapp_sender.process_scheduled_messages()
                
                if success:
                    self.logger.info("WhatsApp messaging completed successfully")
                else:
                    self.logger.warning("WhatsApp messaging completed with some failures")
            else:
                self.logger.debug("No WhatsApp messages scheduled for now")
                
        except Exception as e:
            self.logger.error(f"Error in WhatsApp messaging automation: {e}")
    
    def run_combo_suggestions(self):
        """Run combo suggestion automation"""
        try:
            self.logger.info("Running combo suggestion automation")
            
            from analytics.combo_engine import ComboEngine
            combo_engine = ComboEngine(self.db_manager)
            
            # Get recent customers who might be interested in combos
            recent_customers = self.get_recent_active_customers()
            
            suggestions_sent = 0
            
            for customer in recent_customers:
                try:
                    # Get customer's recent purchases
                    recent_purchases = self.get_customer_recent_purchases(customer['id'])
                    
                    for purchase in recent_purchases:
                        # Get combo suggestions for the product
                        suggestions = combo_engine.get_suggestions_for_product(purchase['product_id'])
                        
                        if suggestions:
                            # Send combo suggestions via WhatsApp
                            if self.whatsapp_sender and customer['phone']:
                                product = self.db_manager.get_product(purchase['product_id'])
                                if product:
                                    success = self.whatsapp_sender.send_combo_suggestion(
                                        customer['phone'], product, suggestions
                                    )
                                    
                                    if success:
                                        suggestions_sent += 1
                                        
                                        # Log the suggestion
                                        with self.db_manager.get_connection() as conn:
                                            cursor = conn.cursor()
                                            cursor.execute('''
                                                INSERT INTO chat_messages 
                                                (customer_id, platform, content, is_from_customer)
                                                VALUES (?, 'whatsapp', ?, 0)
                                            ''', (customer['id'], f"Combo suggestion sent for {product.name}"))
                                            conn.commit()
                            
                            # Only send one combo suggestion per customer per hour
                            break
                    
                    # Small delay between customers
                    time.sleep(2)
                    
                except Exception as e:
                    self.logger.error(f"Error processing combo suggestions for customer {customer['id']}: {e}")
                    continue
            
            if suggestions_sent > 0:
                self.logger.info(f"Combo suggestions sent to {suggestions_sent} customers")
            else:
                self.logger.debug("No combo suggestions sent")
                
        except Exception as e:
            self.logger.error(f"Error in combo suggestion automation: {e}")
    
    def get_recent_active_customers(self, hours: int = 24) -> list:
        """Get customers who have been active recently"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, name, phone, platform
                    FROM customers 
                    WHERE last_interaction >= datetime('now', '-{} hours')
                    AND phone IS NOT NULL
                    ORDER BY last_interaction DESC
                    LIMIT 20
                '''.format(hours))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            self.logger.error(f"Error getting recent active customers: {e}")
            return []
    
    def get_customer_recent_purchases(self, customer_id: int, days: int = 7) -> list:
        """Get customer's recent purchases"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT product_id, created_at
                    FROM sales 
                    WHERE customer_phone = (SELECT phone FROM customers WHERE id = ?)
                    AND created_at >= datetime('now', '-{} days')
                    ORDER BY created_at DESC
                '''.format(days), (customer_id,))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            self.logger.error(f"Error getting customer purchases: {e}")
            return []
    
    def run_database_cleanup(self):
        """Run database cleanup tasks"""
        try:
            self.logger.info("Running database cleanup")
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Clean up old chat messages (older than 90 days)
                cursor.execute('''
                    DELETE FROM chat_messages 
                    WHERE timestamp < datetime('now', '-90 days')
                ''')
                deleted_messages = cursor.rowcount
                
                # Clean up failed posting schedules (older than 7 days)
                cursor.execute('''
                    DELETE FROM posting_schedules 
                    WHERE status = 'failed' 
                    AND created_at < datetime('now', '-7 days')
                ''')
                deleted_schedules = cursor.rowcount
                
                # Reset posting schedules that are stuck in 'posting' status
                cursor.execute('''
                    UPDATE posting_schedules 
                    SET status = 'pending' 
                    WHERE status = 'posting' 
                    AND created_at < datetime('now', '-1 hour')
                ''')
                reset_schedules = cursor.rowcount
                
                conn.commit()
            
            self.logger.info(f"Database cleanup completed: {deleted_messages} messages, {deleted_schedules} schedules deleted, {reset_schedules} schedules reset")
            
        except Exception as e:
            self.logger.error(f"Error in database cleanup: {e}")
    
    def update_analytics(self):
        """Update analytics and cached data"""
        try:
            self.logger.info("Updating analytics cache")
            
            # This could include pre-calculating analytics data
            # or updating cached statistics for better performance
            
            # For now, just log that analytics update ran
            self.logger.info("Analytics update completed")
            
        except Exception as e:
            self.logger.error(f"Error updating analytics: {e}")
    
    def system_health_check(self):
        """Perform system health checks"""
        try:
            self.logger.info("Running system health check")
            
            health_status = {
                'database': False,
                'whatsapp_api': False,
                'facebook_api': False,
                'disk_space': False
            }
            
            # Check database connectivity
            try:
                with self.db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute('SELECT 1')
                    health_status['database'] = True
            except Exception as e:
                self.logger.error(f"Database health check failed: {e}")
            
            # Check WhatsApp API
            if self.whatsapp_sender:
                health_status['whatsapp_api'] = self.whatsapp_sender.test_connection()
            
            # Check Facebook API (basic test)
            facebook_token = self.api_config.get_facebook_token()
            if facebook_token and facebook_token != "your_facebook_token":
                try:
                    import requests
                    response = requests.get(f"https://graph.facebook.com/me?access_token={facebook_token}", timeout=10)
                    health_status['facebook_api'] = response.status_code == 200
                except:
                    pass
            
            # Check disk space
            try:
                import shutil
                disk_usage = shutil.disk_usage('.')
                free_gb = disk_usage.free / (1024**3)
                health_status['disk_space'] = free_gb > 1.0  # At least 1GB free
            except:
                pass
            
            # Log health status
            healthy_components = sum(health_status.values())
            total_components = len(health_status)
            
            self.logger.info(f"System health: {healthy_components}/{total_components} components healthy")
            
            for component, status in health_status.items():
                if not status:
                    self.logger.warning(f"{component} health check failed")
            
            # Store health check results
            import json
            self.db_manager.save_api_credential('system', 'health_check', json.dumps({
                'timestamp': datetime.now().isoformat(),
                'status': health_status,
                'healthy_components': healthy_components,
                'total_components': total_components
            }))
            
        except Exception as e:
            self.logger.error(f"Error in system health check: {e}")
    
    def add_custom_job(self, func, interval_minutes: int, job_name: str = None):
        """Add a custom scheduled job"""
        try:
            schedule.every(interval_minutes).minutes.do(func)
            self.logger.info(f"Custom job '{job_name or func.__name__}' scheduled every {interval_minutes} minutes")
        except Exception as e:
            self.logger.error(f"Error adding custom job: {e}")
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get current scheduler status"""
        try:
            return {
                'running': self.running,
                'jobs_count': len(schedule.jobs),
                'next_run': str(schedule.next_run()) if schedule.jobs else None,
                'modules': {
                    'facebook_poster': self.facebook_poster is not None,
                    'whatsapp_sender': self.whatsapp_sender is not None
                }
            }
        except Exception as e:
            self.logger.error(f"Error getting scheduler status: {e}")
            return {'error': str(e)}
