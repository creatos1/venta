"""
WhatsApp Business API integration module
Handles automated messaging via WhatsApp Business Cloud API
"""

import os
import logging
import requests
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import time

from models import Product, Customer

class WhatsAppSender:
    """Handles WhatsApp Business API messaging"""
    
    def __init__(self, db_manager, api_config):
        self.db_manager = db_manager
        self.api_config = api_config
        self.logger = logging.getLogger(__name__)
        
        # WhatsApp Business API endpoints
        self.base_url = "https://graph.facebook.com/v18.0"
        
    def get_credentials(self):
        """Get WhatsApp API credentials"""
        return {
            'token': self.api_config.get_whatsapp_token(),
            'phone_id': self.api_config.get_whatsapp_phone_id(),
            'verify_token': self.api_config.get_whatsapp_verify_token()
        }
    
    def test_connection(self) -> bool:
        """Test WhatsApp Business API connection"""
        try:
            creds = self.get_credentials()
            if not creds['token'] or not creds['phone_id']:
                self.logger.error("WhatsApp credentials not configured")
                return False
            
            # Test API connection
            url = f"{self.base_url}/{creds['phone_id']}"
            headers = {"Authorization": f"Bearer {creds['token']}"}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.logger.info(f"WhatsApp API connection successful: {data.get('display_phone_number', 'Unknown')}")
                return True
            else:
                self.logger.error(f"WhatsApp API connection failed: {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error testing WhatsApp connection: {e}")
            return False
    
    def send_text_message(self, recipient: str, message: str) -> bool:
        """Send a text message via WhatsApp Business API"""
        try:
            creds = self.get_credentials()
            if not creds['token'] or not creds['phone_id']:
                self.logger.error("WhatsApp credentials not configured")
                return False
            
            # Clean recipient number (remove special characters)
            clean_recipient = ''.join(filter(str.isdigit, recipient))
            if not clean_recipient.startswith('57'):  # Add Colombia country code if needed
                clean_recipient = '57' + clean_recipient
            
            url = f"{self.base_url}/{creds['phone_id']}/messages"
            headers = {
                "Authorization": f"Bearer {creds['token']}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "messaging_product": "whatsapp",
                "to": clean_recipient,
                "type": "text",
                "text": {
                    "body": message
                }
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                self.logger.info(f"WhatsApp message sent successfully to {recipient}")
                return True
            else:
                self.logger.error(f"Failed to send WhatsApp message: {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending WhatsApp message: {e}")
            return False
    
    def send_template_message(self, recipient: str, template_name: str, parameters: List[str] = None) -> bool:
        """Send a template message via WhatsApp Business API"""
        try:
            creds = self.get_credentials()
            if not creds['token'] or not creds['phone_id']:
                return False
            
            clean_recipient = ''.join(filter(str.isdigit, recipient))
            if not clean_recipient.startswith('57'):
                clean_recipient = '57' + clean_recipient
            
            url = f"{self.base_url}/{creds['phone_id']}/messages"
            headers = {
                "Authorization": f"Bearer {creds['token']}",
                "Content-Type": "application/json"
            }
            
            template_payload = {
                "name": template_name,
                "language": {"code": "es"}
            }
            
            if parameters:
                template_payload["components"] = [{
                    "type": "body",
                    "parameters": [{"type": "text", "text": param} for param in parameters]
                }]
            
            payload = {
                "messaging_product": "whatsapp",
                "to": clean_recipient,
                "type": "template",
                "template": template_payload
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                self.logger.info(f"WhatsApp template message sent to {recipient}")
                return True
            else:
                self.logger.error(f"Failed to send WhatsApp template: {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending WhatsApp template message: {e}")
            return False
    
    def send_product_message(self, recipient: str, product: Product, template: str = None) -> bool:
        """Send a product information message"""
        try:
            if not template:
                template = """🛍️ *{product_name}*

💰 *Precio: ${price}*
📝 {description}

✅ Calidad garantizada
🚚 Envío disponible
💬 Escríbenos para más info

¡No te quedes sin el tuyo!"""
            
            # Format message with product information
            message = template.format(
                product_name=product.name,
                price=product.price,
                description=product.description,
                category=product.category,
                stock=product.stock
            )
            
            return self.send_text_message(recipient, message)
            
        except Exception as e:
            self.logger.error(f"Error sending product message: {e}")
            return False
    
    def send_combo_suggestion(self, recipient: str, main_product: Product, suggested_products: List[Dict]) -> bool:
        """Send combo suggestion message"""
        try:
            message = f"🎯 *¡Oferta especial!*\n\n"
            message += f"Has visto: *{main_product.name}*\n"
            message += f"💰 Precio: ${main_product.price}\n\n"
            
            message += "🔥 *Combos recomendados:*\n\n"
            
            for combo in suggested_products:
                discount_price = combo['discounted_price']
                savings = combo['original_price'] - discount_price
                
                message += f"📦 *{combo['suggested_product_name']}*\n"
                message += f"~~${combo['original_price']}~~ → *${discount_price:.2f}*\n"
                message += f"💸 Ahorro: ${savings:.2f}\n\n"
            
            message += "✨ *¡Aprovecha estas ofertas únicas!*\n"
            message += "💬 Escríbenos para más información"
            
            return self.send_text_message(recipient, message)
            
        except Exception as e:
            self.logger.error(f"Error sending combo suggestion: {e}")
            return False
    
    def send_bulk_message(self, recipients: List[str], message: str, delay: int = 2) -> Dict[str, int]:
        """Send message to multiple recipients"""
        results = {'success': 0, 'failed': 0}
        
        try:
            for recipient in recipients:
                if self.send_text_message(recipient, message):
                    results['success'] += 1
                else:
                    results['failed'] += 1
                
                # Delay between messages to avoid rate limiting
                if delay > 0:
                    time.sleep(delay)
            
            self.logger.info(f"Bulk message completed: {results['success']} sent, {results['failed']} failed")
            
        except Exception as e:
            self.logger.error(f"Error in bulk messaging: {e}")
        
        return results
    
    def send_to_groups(self, group_ids: List[str], message: str) -> Dict[str, int]:
        """Send message to WhatsApp groups (Business API limitation: cannot send to groups directly)"""
        # Note: WhatsApp Business API doesn't support group messaging directly
        # This would require WhatsApp Web automation or manual group management
        
        self.logger.warning("WhatsApp Business API does not support direct group messaging")
        self.logger.info("Consider using WhatsApp Web automation for group messaging")
        
        return {'success': 0, 'failed': len(group_ids)}
    
    def process_scheduled_messages(self):
        """Process scheduled WhatsApp messages"""
        try:
            # Get WhatsApp posting schedules
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT ps.*, p.* FROM posting_schedules ps
                    JOIN products p ON ps.product_id = p.id
                    WHERE ps.platform = 'whatsapp' 
                    AND ps.status = 'pending' 
                    AND ps.scheduled_time <= datetime('now')
                ''')
                
                scheduled_messages = cursor.fetchall()
            
            if not scheduled_messages:
                self.logger.info("No WhatsApp messages scheduled")
                return True
            
            # Get WhatsApp settings for groups and templates
            settings_json = self.db_manager.get_api_credential('whatsapp', 'settings')
            settings = json.loads(settings_json) if settings_json else {}
            groups = settings.get('groups', [])
            template = settings.get('template', '')
            
            success_count = 0
            
            for msg_row in scheduled_messages:
                try:
                    product = Product(
                        id=msg_row['id'],
                        name=msg_row['name'],
                        description=msg_row['description'],
                        price=msg_row['price'],
                        category=msg_row['category'],
                        image_url=msg_row['image_url']
                    )
                    
                    message_template = msg_row['message_template'] or template
                    
                    # For WhatsApp groups, we would normally send to group administrators
                    # or use WhatsApp Web automation since Business API doesn't support groups
                    
                    # Instead, let's send to recent customers who might be interested
                    recent_customers = self.get_recent_customers_for_product(product.id)
                    
                    if recent_customers:
                        results = self.send_product_notifications(recent_customers, product, message_template)
                        
                        if results['success'] > 0:
                            success_count += 1
                            
                            # Update schedule status
                            with self.db_manager.get_connection() as conn:
                                cursor = conn.cursor()
                                cursor.execute('''
                                    UPDATE posting_schedules 
                                    SET status='posted', last_posted=datetime('now')
                                    WHERE id=?
                                ''', (msg_row['id'],))
                                conn.commit()
                            
                            self.logger.info(f"WhatsApp notifications sent for {product.name}: {results['success']} recipients")
                    
                    # Delay between products
                    time.sleep(5)
                    
                except Exception as e:
                    self.logger.error(f"Error processing WhatsApp schedule: {e}")
                    
                    # Mark as failed
                    with self.db_manager.get_connection() as conn:
                        cursor = conn.cursor()
                        cursor.execute('''
                            UPDATE posting_schedules 
                            SET status='failed'
                            WHERE id=?
                        ''', (msg_row['id'],))
                        conn.commit()
                    continue
            
            self.logger.info(f"WhatsApp messaging completed: {success_count}/{len(scheduled_messages)} successful")
            return success_count > 0
            
        except Exception as e:
            self.logger.error(f"Error processing scheduled WhatsApp messages: {e}")
            return False
    
    def get_recent_customers_for_product(self, product_id: int, days: int = 30) -> List[Customer]:
        """Get recent customers who might be interested in a product"""
        try:
            customers = []
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get customers who have purchased similar products or from same category
                cursor.execute('''
                    SELECT DISTINCT c.* FROM customers c
                    JOIN sales s ON c.phone = s.customer_phone
                    JOIN products p ON s.product_id = p.id
                    WHERE (p.category = (SELECT category FROM products WHERE id = ?) 
                           OR s.product_id = ?)
                    AND c.platform IN ('whatsapp', 'manual')
                    AND c.phone IS NOT NULL
                    AND c.last_interaction >= datetime('now', '-{} days')
                    LIMIT 50
                '''.format(days), (product_id, product_id))
                
                for row in cursor.fetchall():
                    customers.append(Customer(
                        id=row['id'],
                        name=row['name'],
                        phone=row['phone'],
                        platform=row['platform'],
                        platform_id=row['platform_id']
                    ))
            
            return customers
            
        except Exception as e:
            self.logger.error(f"Error getting recent customers: {e}")
            return []
    
    def send_product_notifications(self, customers: List[Customer], product: Product, template: str) -> Dict[str, int]:
        """Send product notifications to a list of customers"""
        results = {'success': 0, 'failed': 0}
        
        try:
            for customer in customers:
                if customer.phone:
                    if self.send_product_message(customer.phone, product, template):
                        results['success'] += 1
                    else:
                        results['failed'] += 1
                    
                    # Small delay between messages
                    time.sleep(1)
            
        except Exception as e:
            self.logger.error(f"Error sending product notifications: {e}")
        
        return results
    
    def handle_incoming_message(self, sender: str, message: str, message_id: str = None) -> Optional[str]:
        """Handle incoming WhatsApp message and generate appropriate response"""
        try:
            # Find or create customer
            customer = self.db_manager.find_customer_by_platform('whatsapp', sender)
            if not customer:
                customer = Customer(
                    platform='whatsapp',
                    platform_id=sender,
                    phone=sender
                )
                customer_id = self.db_manager.create_customer(customer)
                customer.id = customer_id
            
            # Log incoming message
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO chat_messages (customer_id, platform, content, is_from_customer)
                    VALUES (?, 'whatsapp', ?, 1)
                ''', (customer.id, message))
                conn.commit()
            
            # Update customer interaction
            self.db_manager.update_customer_interaction(customer.id)
            
            # Generate response using response handler
            from chatbot.response_handler import ResponseHandler
            response_handler = ResponseHandler(self.db_manager)
            response = response_handler.generate_response(message, customer)
            
            if response:
                # Send response
                if self.send_text_message(sender, response):
                    # Log outgoing message
                    with self.db_manager.get_connection() as conn:
                        cursor = conn.cursor()
                        cursor.execute('''
                            INSERT INTO chat_messages (customer_id, platform, content, is_from_customer)
                            VALUES (?, 'whatsapp', ?, 0)
                        ''', (customer.id, response))
                        conn.commit()
                    
                    return response
            
        except Exception as e:
            self.logger.error(f"Error handling incoming WhatsApp message: {e}")
        
        return None
    
    def webhook_handler(self, request_data: Dict) -> Dict[str, Any]:
        """Handle WhatsApp webhook requests"""
        try:
            if request_data.get('object') == 'whatsapp_business_account':
                entries = request_data.get('entry', [])
                
                for entry in entries:
                    changes = entry.get('changes', [])
                    
                    for change in changes:
                        if change.get('field') == 'messages':
                            value = change.get('value', {})
                            messages = value.get('messages', [])
                            
                            for message in messages:
                                sender = message.get('from')
                                message_type = message.get('type')
                                message_id = message.get('id')
                                
                                if message_type == 'text':
                                    text_content = message.get('text', {}).get('body', '')
                                    self.handle_incoming_message(sender, text_content, message_id)
                
                return {'status': 'success'}
            
        except Exception as e:
            self.logger.error(f"Error processing WhatsApp webhook: {e}")
        
        return {'status': 'error'}
