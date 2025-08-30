"""
Telegram chatbot implementation for the Sales Automation Platform
Handles Telegram bot operations and automated responses
"""

import os
import logging
import json
import time
import threading
from datetime import datetime
from typing import Dict, Any, Optional, List
import requests

from models import Customer, ChatMessage
from chatbot.response_handler import ResponseHandler

class TelegramBot:
    """Telegram Bot API implementation"""
    
    def __init__(self, db_manager, api_config):
        self.db_manager = db_manager
        self.api_config = api_config
        self.logger = logging.getLogger(__name__)
        
        self.running = False
        self.polling_thread = None
        self.response_handler = ResponseHandler(db_manager)
        
        # Telegram API configuration
        self.base_url = "https://api.telegram.org/bot"
        self.last_update_id = 0
        
    def start(self):
        """Start the Telegram bot"""
        try:
            if self.running:
                self.logger.warning("Telegram bot is already running")
                return
            
            # Verify API credentials
            if not self.verify_credentials():
                self.logger.error("Telegram bot token not properly configured")
                return
            
            self.running = True
            self.logger.info("Starting Telegram bot")
            
            # Set bot commands
            self.set_bot_commands()
            
            # Start message polling
            self.start_polling()
            
        except Exception as e:
            self.logger.error(f"Error starting Telegram bot: {e}")
            self.running = False
    
    def stop(self):
        """Stop the Telegram bot"""
        try:
            self.running = False
            self.logger.info("Stopping Telegram bot")
            
            if self.polling_thread and self.polling_thread.is_alive():
                self.polling_thread.join(timeout=5)
                
        except Exception as e:
            self.logger.error(f"Error stopping Telegram bot: {e}")
    
    def verify_credentials(self) -> bool:
        """Verify Telegram bot token"""
        try:
            token = self.api_config.get_telegram_token()
            
            if not token or token == "your_telegram_token":
                return False
            
            # Test bot token
            url = f"{self.base_url}{token}/getMe"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    bot_info = data.get('result', {})
                    self.logger.info(f"Telegram bot verified: @{bot_info.get('username', 'unknown')}")
                    return True
            
            self.logger.error(f"Telegram bot verification failed: {response.text}")
            return False
                
        except Exception as e:
            self.logger.error(f"Error verifying Telegram credentials: {e}")
            return False
    
    def set_bot_commands(self):
        """Set bot commands menu"""
        try:
            token = self.api_config.get_telegram_token()
            
            commands = [
                {"command": "start", "description": "Iniciar conversación"},
                {"command": "catalogo", "description": "Ver catálogo de productos"},
                {"command": "ofertas", "description": "Ver ofertas especiales"},
                {"command": "contacto", "description": "Información de contacto"},
                {"command": "ayuda", "description": "Obtener ayuda"}
            ]
            
            url = f"{self.base_url}{token}/setMyCommands"
            payload = {"commands": commands}
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                self.logger.info("Telegram bot commands set successfully")
            else:
                self.logger.warning(f"Failed to set bot commands: {response.text}")
                
        except Exception as e:
            self.logger.error(f"Error setting bot commands: {e}")
    
    def start_polling(self):
        """Start polling for messages"""
        def poll_updates():
            while self.running:
                try:
                    updates = self.get_updates()
                    
                    for update in updates:
                        self.process_update(update)
                        self.last_update_id = update.get('update_id', 0) + 1
                    
                    time.sleep(1)  # Poll every second
                    
                except Exception as e:
                    self.logger.error(f"Error in polling loop: {e}")
                    time.sleep(5)  # Wait before retry
        
        self.polling_thread = threading.Thread(target=poll_updates, daemon=True)
        self.polling_thread.start()
        self.logger.info("Telegram message polling started")
    
    def get_updates(self) -> List[Dict[str, Any]]:
        """Get updates from Telegram"""
        try:
            token = self.api_config.get_telegram_token()
            
            url = f"{self.base_url}{token}/getUpdates"
            params = {
                "offset": self.last_update_id,
                "timeout": 10,
                "allowed_updates": ["message", "callback_query"]
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    return data.get('result', [])
            else:
                self.logger.error(f"Telegram API error: {response.text}")
            
            return []
                
        except Exception as e:
            self.logger.error(f"Error getting Telegram updates: {e}")
            return []
    
    def process_update(self, update: Dict[str, Any]):
        """Process incoming Telegram update"""
        try:
            # Handle regular messages
            if 'message' in update:
                self.process_message(update['message'])
            
            # Handle callback queries (inline keyboard responses)
            elif 'callback_query' in update:
                self.process_callback_query(update['callback_query'])
                
        except Exception as e:
            self.logger.error(f"Error processing Telegram update: {e}")
    
    def process_message(self, message_data: Dict[str, Any]):
        """Process incoming Telegram message"""
        try:
            chat = message_data.get('chat', {})
            user = message_data.get('from', {})
            message_id = message_data.get('message_id')
            date = message_data.get('date')
            
            chat_id = str(chat.get('id'))
            user_id = str(user.get('id'))
            username = user.get('username', '')
            first_name = user.get('first_name', '')
            last_name = user.get('last_name', '')
            
            # Extract message content
            content = ""
            message_type = "text"
            
            if 'text' in message_data:
                content = message_data['text']
                message_type = "text"
            elif 'photo' in message_data:
                content = f"[Photo] {message_data.get('caption', '')}"
                message_type = "photo"
            elif 'document' in message_data:
                doc = message_data['document']
                content = f"[Document] {doc.get('file_name', 'Unknown')}"
                message_type = "document"
            elif 'audio' in message_data:
                content = "[Audio message]"
                message_type = "audio"
            elif 'video' in message_data:
                content = f"[Video] {message_data.get('caption', '')}"
                message_type = "video"
            elif 'sticker' in message_data:
                sticker = message_data['sticker']
                content = f"[Sticker] {sticker.get('emoji', '🙂')}"
                message_type = "sticker"
            else:
                content = "[Unsupported message type]"
                message_type = "other"
            
            if not content.strip():
                return
            
            self.logger.info(f"Received Telegram message from {first_name} (@{username}): {content[:50]}...")
            
            # Find or create customer
            customer = self.db_manager.find_customer_by_platform('telegram', user_id)
            if not customer:
                full_name = f"{first_name} {last_name}".strip() or f"Telegram User {user_id[-4:]}"
                
                customer = Customer(
                    name=full_name,
                    platform='telegram',
                    platform_id=user_id
                )
                customer_id = self.db_manager.create_customer(customer)
                customer.id = customer_id
                self.logger.info(f"Created new Telegram customer: {full_name}")
            
            # Save incoming message
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO chat_messages (customer_id, platform, message_type, content, is_from_customer)
                    VALUES (?, 'telegram', ?, ?, 1)
                ''', (customer.id, message_type, content))
                conn.commit()
            
            # Update customer interaction timestamp
            self.db_manager.update_customer_interaction(customer.id)
            
            # Process commands and generate responses
            if message_type == 'text':
                response = self.handle_message_content(content, customer, chat_id)
                
                if response:
                    success = self.send_message(chat_id, response)
                    
                    if success:
                        # Save outgoing message
                        with self.db_manager.get_connection() as conn:
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO chat_messages (customer_id, platform, message_type, content, is_from_customer)
                                VALUES (?, 'telegram', 'text', ?, 0)
                            ''', (customer.id, response))
                            conn.commit()
                        
                        self.logger.info(f"Sent Telegram response to {first_name}")
            
        except Exception as e:
            self.logger.error(f"Error processing Telegram message: {e}")
    
    def process_callback_query(self, callback_data: Dict[str, Any]):
        """Process callback query from inline keyboard"""
        try:
            query_id = callback_data.get('id')
            user = callback_data.get('from', {})
            data = callback_data.get('data', '')
            message = callback_data.get('message', {})
            
            chat_id = str(message.get('chat', {}).get('id'))
            user_id = str(user.get('id'))
            
            # Answer the callback query
            self.answer_callback_query(query_id)
            
            # Find customer
            customer = self.db_manager.find_customer_by_platform('telegram', user_id)
            if not customer:
                return
            
            # Process callback data
            if data.startswith('product_'):
                product_id = int(data.split('_')[1])
                self.send_product_details(chat_id, product_id)
            elif data.startswith('category_'):
                category = data.split('_', 1)[1]
                self.send_category_products(chat_id, category)
            elif data == 'catalog':
                self.send_catalog(chat_id)
            elif data == 'offers':
                self.send_offers(chat_id)
            
        except Exception as e:
            self.logger.error(f"Error processing callback query: {e}")
    
    def handle_message_content(self, content: str, customer: Customer, chat_id: str) -> Optional[str]:
        """Handle message content and generate appropriate response"""
        try:
            content_lower = content.lower().strip()
            
            # Handle commands
            if content_lower.startswith('/'):
                return self.handle_command(content_lower, chat_id)
            
            # Use response handler for regular messages
            return self.response_handler.generate_response(content, customer)
            
        except Exception as e:
            self.logger.error(f"Error handling message content: {e}")
            return None
    
    def handle_command(self, command: str, chat_id: str) -> Optional[str]:
        """Handle bot commands"""
        try:
            if command == '/start':
                self.send_welcome_message(chat_id)
                return None
            elif command == '/catalogo':
                self.send_catalog(chat_id)
                return None
            elif command == '/ofertas':
                self.send_offers(chat_id)
                return None
            elif command == '/contacto':
                return """📞 *Información de Contacto*

🏪 **Tu Tienda Virtual**
📱 WhatsApp: +57 XXX XXX XXXX
📧 Email: ventas@tutienda.com
🌐 Web: www.tutienda.com

🕒 **Horarios de Atención:**
Lunes a Viernes: 8:00 AM - 6:00 PM
Sábados: 9:00 AM - 4:00 PM

¡Estamos aquí para ayudarte! 😊"""
            
            elif command == '/ayuda':
                return """🤖 *Comandos Disponibles:*

/catalogo - Ver todos los productos
/ofertas - Ver ofertas especiales
/contacto - Información de contacto
/ayuda - Este mensaje de ayuda

💬 *También puedes:*
• Preguntar por productos específicos
• Solicitar precios y disponibilidad
• Hacer pedidos directamente

¿En qué puedo ayudarte? 😊"""
            
            else:
                return "Comando no reconocido. Usa /ayuda para ver los comandos disponibles."
                
        except Exception as e:
            self.logger.error(f"Error handling command: {e}")
            return "Error procesando comando."
    
    def send_welcome_message(self, chat_id: str):
        """Send welcome message with inline keyboard"""
        try:
            message = """🛍️ *¡Bienvenido a Tu Tienda Virtual!*

Aquí puedes:
✅ Ver nuestro catálogo completo
🔥 Descubrir ofertas especiales
💬 Hacer consultas sobre productos
🛒 Realizar pedidos fácilmente

¿Qué te gustaría hacer?"""
            
            keyboard = {
                "inline_keyboard": [
                    [
                        {"text": "🛍️ Ver Catálogo", "callback_data": "catalog"},
                        {"text": "🔥 Ofertas", "callback_data": "offers"}
                    ],
                    [
                        {"text": "📞 Contacto", "callback_data": "contact"},
                        {"text": "❓ Ayuda", "callback_data": "help"}
                    ]
                ]
            }
            
            self.send_message(chat_id, message, reply_markup=keyboard)
            
        except Exception as e:
            self.logger.error(f"Error sending welcome message: {e}")
    
    def send_catalog(self, chat_id: str):
        """Send product catalog"""
        try:
            products = self.db_manager.get_all_products(active_only=True)
            
            if not products:
                self.send_message(chat_id, "😔 No hay productos disponibles en este momento.")
                return
            
            # Group products by category
            categories = {}
            for product in products:
                category = product.category or 'Otros'
                if category not in categories:
                    categories[category] = []
                categories[category].append(product)
            
            message = "🛍️ *Catálogo de Productos*\n\nSelecciona una categoría:"
            
            keyboard_rows = []
            for category in sorted(categories.keys()):
                keyboard_rows.append([{"text": f"📂 {category}", "callback_data": f"category_{category}"}])
            
            keyboard = {"inline_keyboard": keyboard_rows}
            
            self.send_message(chat_id, message, reply_markup=keyboard)
            
        except Exception as e:
            self.logger.error(f"Error sending catalog: {e}")
    
    def send_category_products(self, chat_id: str, category: str):
        """Send products from specific category"""
        try:
            products = self.db_manager.get_all_products(active_only=True)
            category_products = [p for p in products if (p.category or 'Otros') == category]
            
            if not category_products:
                self.send_message(chat_id, f"😔 No hay productos en la categoría '{category}'.")
                return
            
            message = f"📂 *{category}*\n\n"
            
            keyboard_rows = []
            for product in category_products[:10]:  # Limit to 10 products
                product_line = f"• {product.name} - ${product.price:.2f}"
                if product.stock <= 0:
                    product_line += " (Agotado)"
                message += product_line + "\n"
                
                keyboard_rows.append([{"text": f"🔍 {product.name}", "callback_data": f"product_{product.id}"}])
            
            keyboard = {"inline_keyboard": keyboard_rows}
            self.send_message(chat_id, message, reply_markup=keyboard)
            
        except Exception as e:
            self.logger.error(f"Error sending category products: {e}")
    
    def send_product_details(self, chat_id: str, product_id: int):
        """Send detailed product information"""
        try:
            product = self.db_manager.get_product(product_id)
            if not product:
                self.send_message(chat_id, "😔 Producto no encontrado.")
                return
            
            message = f"""🛍️ *{product.name}*

💰 **Precio:** ${product.price:.2f}
📝 **Descripción:** {product.description}
📂 **Categoría:** {product.category or 'Sin categoría'}
📦 **Stock:** {product.stock} unidades"""
            
            if product.stock <= 0:
                message += "\n\n❌ *Producto agotado*"
            else:
                message += "\n\n✅ *Disponible*"
            
            # Add combo suggestions if available
            combo_suggestions = self.db_manager.get_combo_suggestions(product_id)
            if combo_suggestions:
                message += "\n\n🔥 **Combos recomendados:**"
                for combo in combo_suggestions[:2]:
                    savings = combo['original_price'] - combo['discounted_price']
                    message += f"\n• {combo['suggested_product_name']} - ${combo['discounted_price']:.2f} (Ahorra ${savings:.2f})"
            
            keyboard = {
                "inline_keyboard": [
                    [{"text": "🛒 Hacer Pedido", "callback_data": f"order_{product_id}"}],
                    [{"text": "🔙 Volver al Catálogo", "callback_data": "catalog"}]
                ]
            }
            
            self.send_message(chat_id, message, reply_markup=keyboard)
            
        except Exception as e:
            self.logger.error(f"Error sending product details: {e}")
    
    def send_offers(self, chat_id: str):
        """Send special offers"""
        try:
            # Get products with combo rules (offers)
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT DISTINCT p.* FROM products p
                    JOIN combo_rules cr ON p.id = cr.suggested_product_id
                    WHERE p.active = 1 AND cr.active = 1
                    ORDER BY cr.discount_percentage DESC
                    LIMIT 5
                ''')
                
                offer_products = cursor.fetchall()
            
            if not offer_products:
                self.send_message(chat_id, "😔 No hay ofertas especiales en este momento.")
                return
            
            message = "🔥 *Ofertas Especiales*\n\n"
            
            keyboard_rows = []
            for product_row in offer_products:
                product_id = product_row['id']
                product_name = product_row['name']
                product_price = product_row['price']
                
                message += f"• {product_name} - ${product_price:.2f}\n"
                keyboard_rows.append([{"text": f"🔍 {product_name}", "callback_data": f"product_{product_id}"}])
            
            keyboard = {"inline_keyboard": keyboard_rows}
            self.send_message(chat_id, message, reply_markup=keyboard)
            
        except Exception as e:
            self.logger.error(f"Error sending offers: {e}")
    
    def send_message(self, chat_id: str, text: str, reply_markup: Dict = None, parse_mode: str = 'Markdown') -> bool:
        """Send message via Telegram Bot API"""
        try:
            token = self.api_config.get_telegram_token()
            
            url = f"{self.base_url}{token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": text,
                "parse_mode": parse_mode
            }
            
            if reply_markup:
                payload["reply_markup"] = reply_markup
            
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                return True
            else:
                self.logger.error(f"Telegram send message error: {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending Telegram message: {e}")
            return False
    
    def answer_callback_query(self, callback_query_id: str, text: str = None, show_alert: bool = False) -> bool:
        """Answer callback query"""
        try:
            token = self.api_config.get_telegram_token()
            
            url = f"{self.base_url}{token}/answerCallbackQuery"
            payload = {"callback_query_id": callback_query_id}
            
            if text:
                payload["text"] = text
            if show_alert:
                payload["show_alert"] = True
            
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200
            
        except Exception as e:
            self.logger.error(f"Error answering callback query: {e}")
            return False
    
    def get_bot_status(self) -> Dict[str, Any]:
        """Get current bot status"""
        try:
            return {
                'running': self.running,
                'polling_active': self.polling_thread and self.polling_thread.is_alive(),
                'credentials_valid': self.verify_credentials(),
                'last_update_id': self.last_update_id,
                'last_activity': datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Error getting bot status: {e}")
            return {'error': str(e)}
