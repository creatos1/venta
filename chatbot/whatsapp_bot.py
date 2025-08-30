"""
WhatsApp chatbot implementation for the Sales Automation Platform
Handles incoming WhatsApp messages and automated responses
"""

import os
import logging
import json
import time
import threading
from datetime import datetime
from typing import Dict, Any, Optional
from flask import Flask, request, jsonify
import requests

from models import Customer, ChatMessage
from chatbot.response_handler import ResponseHandler

class WhatsAppBot:
    """WhatsApp Business API chatbot"""
    
    def __init__(self, db_manager, api_config):
        self.db_manager = db_manager
        self.api_config = api_config
        self.logger = logging.getLogger(__name__)
        
        self.running = False
        self.webhook_app = None
        self.webhook_thread = None
        self.response_handler = ResponseHandler(db_manager)
        
        # WhatsApp API configuration
        self.base_url = "https://graph.facebook.com/v18.0"
        
    def start(self):
        """Start the WhatsApp bot"""
        try:
            if self.running:
                self.logger.warning("WhatsApp bot is already running")
                return
            
            # Verify API credentials
            if not self.verify_credentials():
                self.logger.error("WhatsApp API credentials not properly configured")
                return
            
            self.running = True
            self.logger.info("Starting WhatsApp bot")
            
            # Start webhook server in a separate thread
            self.start_webhook_server()
            
            # Start message polling (alternative to webhook)
            self.start_message_polling()
            
        except Exception as e:
            self.logger.error(f"Error starting WhatsApp bot: {e}")
            self.running = False
    
    def stop(self):
        """Stop the WhatsApp bot"""
        try:
            self.running = False
            self.logger.info("Stopping WhatsApp bot")
            
            if self.webhook_thread and self.webhook_thread.is_alive():
                self.webhook_thread.join(timeout=5)
                
        except Exception as e:
            self.logger.error(f"Error stopping WhatsApp bot: {e}")
    
    def verify_credentials(self) -> bool:
        """Verify WhatsApp API credentials"""
        try:
            token = self.api_config.get_whatsapp_token()
            phone_id = self.api_config.get_whatsapp_phone_id()
            
            if not token or not phone_id:
                return False
            
            # Test API connection
            url = f"{self.base_url}/{phone_id}"
            headers = {"Authorization": f"Bearer {token}"}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.logger.info(f"WhatsApp API verified: {data.get('display_phone_number', 'Unknown')}")
                return True
            else:
                self.logger.error(f"WhatsApp API verification failed: {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error verifying WhatsApp credentials: {e}")
            return False
    
    def start_webhook_server(self):
        """Start Flask webhook server for WhatsApp"""
        try:
            self.webhook_app = Flask(__name__)
            
            @self.webhook_app.route('/webhook', methods=['GET', 'POST'])
            def webhook():
                if request.method == 'GET':
                    return self.verify_webhook(request)
                elif request.method == 'POST':
                    return self.handle_webhook(request)
            
            # Start webhook server in thread
            def run_webhook():
                try:
                    # Use a different port for webhook (8001) to avoid conflicts
                    self.webhook_app.run(host='0.0.0.0', port=8001, debug=False, use_reloader=False)
                except Exception as e:
                    self.logger.error(f"Webhook server error: {e}")
            
            self.webhook_thread = threading.Thread(target=run_webhook, daemon=True)
            self.webhook_thread.start()
            
            self.logger.info("WhatsApp webhook server started on port 8001")
            
        except Exception as e:
            self.logger.error(f"Error starting webhook server: {e}")
    
    def verify_webhook(self, request):
        """Verify webhook for WhatsApp"""
        try:
            verify_token = self.api_config.get_whatsapp_verify_token()
            
            if request.args.get('hub.verify_token') == verify_token:
                return request.args.get('hub.challenge')
            else:
                return 'Invalid verify token', 403
                
        except Exception as e:
            self.logger.error(f"Webhook verification error: {e}")
            return 'Verification failed', 500
    
    def handle_webhook(self, request):
        """Handle incoming webhook from WhatsApp"""
        try:
            data = request.get_json()
            
            if data.get('object') == 'whatsapp_business_account':
                entries = data.get('entry', [])
                
                for entry in entries:
                    changes = entry.get('changes', [])
                    
                    for change in changes:
                        if change.get('field') == 'messages':
                            value = change.get('value', {})
                            
                            # Handle incoming messages
                            messages = value.get('messages', [])
                            for message in messages:
                                self.process_incoming_message(message)
                            
                            # Handle message status updates
                            statuses = value.get('statuses', [])
                            for status in statuses:
                                self.process_message_status(status)
            
            return jsonify({'status': 'success'})
            
        except Exception as e:
            self.logger.error(f"Webhook handling error: {e}")
            return jsonify({'status': 'error'}), 500
    
    def start_message_polling(self):
        """Start polling for messages (alternative to webhook)"""
        def poll_messages():
            while self.running:
                try:
                    # For WhatsApp Business API, polling is not directly supported
                    # This would typically be handled via webhooks
                    # We can implement a basic health check here instead
                    
                    time.sleep(30)  # Check every 30 seconds
                    
                    if self.running:
                        # Verify connection is still active
                        if not self.verify_credentials():
                            self.logger.warning("WhatsApp API connection lost")
                            time.sleep(60)  # Wait before retry
                
                except Exception as e:
                    self.logger.error(f"Error in message polling: {e}")
                    time.sleep(60)
        
        polling_thread = threading.Thread(target=poll_messages, daemon=True)
        polling_thread.start()
        self.logger.info("WhatsApp message polling started")
    
    def process_incoming_message(self, message_data: Dict[str, Any]):
        """Process incoming WhatsApp message"""
        try:
            sender = message_data.get('from')
            message_id = message_data.get('id')
            message_type = message_data.get('type')
            timestamp = message_data.get('timestamp')
            
            if not sender:
                return
            
            # Extract message content based on type
            content = ""
            if message_type == 'text':
                content = message_data.get('text', {}).get('body', '')
            elif message_type == 'image':
                content = f"[Image] {message_data.get('image', {}).get('caption', '')}"
            elif message_type == 'document':
                content = f"[Document] {message_data.get('document', {}).get('filename', 'Unknown')}"
            elif message_type == 'audio':
                content = "[Audio message]"
            elif message_type == 'video':
                content = f"[Video] {message_data.get('video', {}).get('caption', '')}"
            else:
                content = f"[{message_type.title()} message]"
            
            if not content.strip():
                return
            
            self.logger.info(f"Received WhatsApp message from {sender}: {content[:50]}...")
            
            # Find or create customer
            customer = self.db_manager.find_customer_by_platform('whatsapp', sender)
            if not customer:
                # Extract name from contact info if available
                profile = message_data.get('profile', {})
                name = profile.get('name', f"WhatsApp User {sender[-4:]}")
                
                customer = Customer(
                    name=name,
                    phone=sender,
                    platform='whatsapp',
                    platform_id=sender
                )
                customer_id = self.db_manager.create_customer(customer)
                customer.id = customer_id
                self.logger.info(f"Created new customer: {name}")
            
            # Save incoming message
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO chat_messages (customer_id, platform, message_type, content, is_from_customer)
                    VALUES (?, 'whatsapp', ?, ?, 1)
                ''', (customer.id, message_type, content))
                conn.commit()
            
            # Update customer interaction timestamp
            self.db_manager.update_customer_interaction(customer.id)
            
            # Generate and send response
            if message_type == 'text' and content.strip():
                response = self.response_handler.generate_response(content, customer)
                
                if response:
                    success = self.send_message(sender, response)
                    
                    if success:
                        # Save outgoing message
                        with self.db_manager.get_connection() as conn:
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO chat_messages (customer_id, platform, message_type, content, is_from_customer)
                                VALUES (?, 'whatsapp', 'text', ?, 0)
                            ''', (customer.id, response))
                            conn.commit()
                        
                        self.logger.info(f"Sent response to {sender}")
                    else:
                        self.logger.error(f"Failed to send response to {sender}")
            
        except Exception as e:
            self.logger.error(f"Error processing incoming WhatsApp message: {e}")
    
    def process_message_status(self, status_data: Dict[str, Any]):
        """Process message status update"""
        try:
            message_id = status_data.get('id')
            status = status_data.get('status')  # sent, delivered, read, failed
            timestamp = status_data.get('timestamp')
            
            # Log status update
            self.logger.debug(f"Message {message_id} status: {status}")
            
            # Here you could update message status in database if needed
            
        except Exception as e:
            self.logger.error(f"Error processing message status: {e}")
    
    def send_message(self, recipient: str, message: str, message_type: str = 'text') -> bool:
        """Send message via WhatsApp Business API"""
        try:
            token = self.api_config.get_whatsapp_token()
            phone_id = self.api_config.get_whatsapp_phone_id()
            
            if not token or not phone_id:
                self.logger.error("WhatsApp credentials not configured")
                return False
            
            # Clean recipient number
            clean_recipient = ''.join(filter(str.isdigit, recipient))
            if len(clean_recipient) >= 10 and not clean_recipient.startswith('57'):
                clean_recipient = '57' + clean_recipient  # Add Colombia country code
            
            url = f"{self.base_url}/{phone_id}/messages"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "messaging_product": "whatsapp",
                "to": clean_recipient,
                "type": message_type,
                message_type: {
                    "body": message
                }
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                return True
            else:
                self.logger.error(f"WhatsApp API error: {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending WhatsApp message: {e}")
            return False
    
    def send_template_message(self, recipient: str, template_name: str, language_code: str = 'es', parameters: list = None) -> bool:
        """Send template message via WhatsApp Business API"""
        try:
            token = self.api_config.get_whatsapp_token()
            phone_id = self.api_config.get_whatsapp_phone_id()
            
            if not token or not phone_id:
                return False
            
            clean_recipient = ''.join(filter(str.isdigit, recipient))
            if len(clean_recipient) >= 10 and not clean_recipient.startswith('57'):
                clean_recipient = '57' + clean_recipient
            
            url = f"{self.base_url}/{phone_id}/messages"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            template_payload = {
                "name": template_name,
                "language": {"code": language_code}
            }
            
            if parameters:
                template_payload["components"] = [{
                    "type": "body",
                    "parameters": [{"type": "text", "text": str(param)} for param in parameters]
                }]
            
            payload = {
                "messaging_product": "whatsapp",
                "to": clean_recipient,
                "type": "template",
                "template": template_payload
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            return response.status_code == 200
            
        except Exception as e:
            self.logger.error(f"Error sending WhatsApp template: {e}")
            return False
    
    def send_product_message(self, recipient: str, product_id: int) -> bool:
        """Send product information message"""
        try:
            product = self.db_manager.get_product(product_id)
            if not product:
                return False
            
            # Get message template from settings
            settings_json = self.db_manager.get_api_credential('whatsapp', 'settings')
            settings = json.loads(settings_json) if settings_json else {}
            template = settings.get('template', '')
            
            if not template:
                template = """🛍️ *{product_name}*

💰 *Precio: ${price}*
📝 {description}

✅ Calidad garantizada
🚚 Envío disponible
💬 Escríbenos para más info

¡No te quedes sin el tuyo!"""
            
            message = template.format(
                product_name=product.name,
                price=product.price,
                description=product.description,
                category=product.category,
                stock=product.stock
            )
            
            return self.send_message(recipient, message)
            
        except Exception as e:
            self.logger.error(f"Error sending product message: {e}")
            return False
    
    def send_combo_suggestion(self, recipient: str, main_product_id: int, combo_suggestions: list) -> bool:
        """Send combo suggestion message"""
        try:
            main_product = self.db_manager.get_product(main_product_id)
            if not main_product or not combo_suggestions:
                return False
            
            message = f"🎯 *¡Oferta especial!*\n\n"
            message += f"Has visto: *{main_product.name}*\n"
            message += f"💰 Precio: ${main_product.price}\n\n"
            
            message += "🔥 *Combos recomendados:*\n\n"
            
            for combo in combo_suggestions[:3]:  # Limit to 3 suggestions
                suggested_product = self.db_manager.get_product(combo['suggested_product_id'])
                if suggested_product:
                    discount_price = combo['discounted_price']
                    savings = combo['original_price'] - discount_price
                    
                    message += f"📦 *{suggested_product.name}*\n"
                    message += f"~~${combo['original_price']:.2f}~~ → *${discount_price:.2f}*\n"
                    message += f"💸 Ahorro: ${savings:.2f}\n\n"
            
            message += "✨ *¡Aprovecha estas ofertas únicas!*\n"
            message += "💬 Escríbenos para más información"
            
            return self.send_message(recipient, message)
            
        except Exception as e:
            self.logger.error(f"Error sending combo suggestion: {e}")
            return False
    
    def get_bot_status(self) -> Dict[str, Any]:
        """Get current bot status"""
        try:
            return {
                'running': self.running,
                'webhook_active': self.webhook_thread and self.webhook_thread.is_alive(),
                'credentials_valid': self.verify_credentials(),
                'last_activity': datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Error getting bot status: {e}")
            return {'error': str(e)}
