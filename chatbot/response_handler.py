"""
Response handler for chatbots
Generates intelligent responses based on user messages and context
"""

import re
import json
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

from models import Customer, Product

class ResponseHandler:
    """Handles response generation for chatbots"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
        
        # Load response patterns and templates
        self.load_response_patterns()
        
    def load_response_patterns(self):
        """Load response patterns from database or defaults"""
        try:
            # Try to load custom responses from database
            settings_json = self.db_manager.get_api_credential('chatbot', 'settings')
            if settings_json:
                settings = json.loads(settings_json)
                self.response_patterns = settings.get('responses', [])
                self.auto_reply_enabled = settings.get('auto_reply', True)
                self.send_catalog_enabled = settings.get('send_catalog', True)
                self.combo_suggestions_enabled = settings.get('combo_suggestions', True)
                self.response_delay = int(settings.get('response_delay', 2))
            else:
                # Use default patterns
                self.load_default_patterns()
                self.auto_reply_enabled = True
                self.send_catalog_enabled = True
                self.combo_suggestions_enabled = True
                self.response_delay = 2
                
        except Exception as e:
            self.logger.error(f"Error loading response patterns: {e}")
            self.load_default_patterns()
    
    def load_default_patterns(self):
        """Load default response patterns"""
        self.response_patterns = [
            {
                "trigger": "hola|buenos días|buenas tardes|buenas noches|hey|saludos",
                "response": "¡Hola! 👋 Gracias por contactarnos. ¿En qué puedo ayudarte hoy?"
            },
            {
                "trigger": "precio|cuanto cuesta|costo|valor",
                "response": "Tenemos excelentes precios en todos nuestros productos. ¿Qué producto específico te interesa? 💰"
            },
            {
                "trigger": "disponible|stock|hay|tienes",
                "response": "Sí, tenemos disponibilidad en varios productos. ¿Cuál específicamente te interesa? 📦"
            },
            {
                "trigger": "envío|envio|delivery|domicilio",
                "response": "Realizamos envíos a todo el país 🚚. El costo varía según tu ubicación. ¿A dónde necesitas el envío?"
            },
            {
                "trigger": "pago|forma de pago|como pagar|transferencia|efectivo",
                "response": "Aceptamos múltiples formas de pago: efectivo, transferencia bancaria, tarjetas de crédito y débito 💳. ¿Cuál prefieres?"
            },
            {
                "trigger": "catalogo|productos|que tienen|que venden",
                "response": "¡Tenemos una gran variedad de productos! Te envío nuestro catálogo completo 📋"
            },
            {
                "trigger": "gracias|muchas gracias|thank you",
                "response": "¡De nada! 😊 Estamos aquí para ayudarte. ¿Hay algo más en lo que pueda asistirte?"
            },
            {
                "trigger": "horario|horarios|abierto|cerrado|atencion",
                "response": "Nuestros horarios de atención son: Lunes a Viernes 8:00 AM - 6:00 PM, Sábados 9:00 AM - 4:00 PM 🕒"
            },
            {
                "trigger": "ubicacion|direccion|donde estan|donde quedan",
                "response": "Realizamos ventas principalmente online con envíos a domicilio 📍. ¿Te gustaría conocer nuestros puntos de entrega?"
            },
            {
                "trigger": "garantia|garantía|devolucion|devolver",
                "response": "Todos nuestros productos tienen garantía de calidad ✅. Si tienes algún problema, estamos aquí para solucionarlo."
            }
        ]
    
    def generate_response(self, message: str, customer: Customer) -> Optional[str]:
        """Generate response based on message content and customer context"""
        try:
            if not self.auto_reply_enabled:
                return None
            
            message_lower = message.lower().strip()
            
            # Check for product-specific queries
            product_response = self.handle_product_query(message_lower, customer)
            if product_response:
                return product_response
            
            # Check for pattern-based responses
            pattern_response = self.match_response_pattern(message_lower)
            if pattern_response:
                # Add catalog if appropriate
                if self.send_catalog_enabled and any(word in message_lower for word in ['catalogo', 'productos', 'que tienen', 'que venden']):
                    catalog_info = self.get_catalog_summary()
                    if catalog_info:
                        return f"{pattern_response}\n\n{catalog_info}"
                
                return pattern_response
            
            # Handle specific product mentions
            mentioned_products = self.find_mentioned_products(message_lower)
            if mentioned_products:
                return self.generate_product_info_response(mentioned_products[0])
            
            # Generate contextual response based on customer history
            contextual_response = self.generate_contextual_response(message_lower, customer)
            if contextual_response:
                return contextual_response
            
            # Default fallback response
            return self.get_fallback_response(customer)
            
        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            return "Disculpa, tuve un problema procesando tu mensaje. ¿Puedes intentar de nuevo?"
    
    def handle_product_query(self, message: str, customer: Customer) -> Optional[str]:
        """Handle specific product queries"""
        try:
            # Look for product names or categories in the message
            products = self.db_manager.get_all_products(active_only=True)
            
            # Check for exact product name matches
            for product in products:
                if product.name.lower() in message:
                    response = self.generate_product_info_response(product)
                    
                    # Add combo suggestions if enabled
                    if self.combo_suggestions_enabled:
                        combo_info = self.get_combo_suggestions_text(product.id)
                        if combo_info:
                            response += f"\n\n{combo_info}"
                    
                    return response
            
            # Check for category matches
            categories = set(p.category for p in products if p.category)
            for category in categories:
                if category.lower() in message:
                    return self.generate_category_response(category)
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error handling product query: {e}")
            return None
    
    def match_response_pattern(self, message: str) -> Optional[str]:
        """Match message against response patterns"""
        try:
            for pattern in self.response_patterns:
                trigger = pattern.get('trigger', '')
                response = pattern.get('response', '')
                
                if re.search(trigger, message, re.IGNORECASE):
                    return response
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error matching response pattern: {e}")
            return None
    
    def find_mentioned_products(self, message: str) -> List[Product]:
        """Find products mentioned in the message"""
        try:
            mentioned = []
            products = self.db_manager.get_all_products(active_only=True)
            
            for product in products:
                # Check for product name or keywords
                product_keywords = [
                    product.name.lower(),
                    *product.name.lower().split(),
                    *product.description.lower().split()[:5]  # First 5 words of description
                ]
                
                for keyword in product_keywords:
                    if len(keyword) > 3 and keyword in message:
                        mentioned.append(product)
                        break
            
            return mentioned
            
        except Exception as e:
            self.logger.error(f"Error finding mentioned products: {e}")
            return []
    
    def generate_product_info_response(self, product: Product) -> str:
        """Generate response with product information"""
        try:
            response = f"📱 *{product.name}*\n\n"
            response += f"💰 Precio: ${product.price:.2f}\n"
            
            if product.description:
                # Limit description length for chat
                desc = product.description[:200]
                if len(product.description) > 200:
                    desc += "..."
                response += f"📝 {desc}\n"
            
            if product.category:
                response += f"📂 Categoría: {product.category}\n"
            
            if product.stock > 0:
                response += f"✅ Disponible ({product.stock} unidades)\n"
            else:
                response += "❌ Agotado temporalmente\n"
            
            response += "\n💬 ¿Te interesa este producto? ¡Escríbenos para más información!"
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error generating product info response: {e}")
            return f"Información sobre {product.name} - ${product.price:.2f}"
    
    def generate_category_response(self, category: str) -> str:
        """Generate response for category query"""
        try:
            products = self.db_manager.get_all_products(active_only=True)
            category_products = [p for p in products if p.category == category]
            
            if not category_products:
                return f"No tenemos productos en la categoría '{category}' en este momento."
            
            response = f"📂 *{category}*\n\nTenemos {len(category_products)} productos disponibles:\n\n"
            
            # Show first 5 products
            for product in category_products[:5]:
                status = "✅" if product.stock > 0 else "❌"
                response += f"{status} {product.name} - ${product.price:.2f}\n"
            
            if len(category_products) > 5:
                response += f"\n... y {len(category_products) - 5} productos más!"
            
            response += "\n💬 ¿Te interesa algún producto específico?"
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error generating category response: {e}")
            return f"Tenemos varios productos en {category}. ¿Te interesa alguno específico?"
    
    def get_combo_suggestions_text(self, product_id: int) -> Optional[str]:
        """Get combo suggestions text for a product"""
        try:
            suggestions = self.db_manager.get_combo_suggestions(product_id)
            
            if not suggestions:
                return None
            
            text = "🔥 *Combos recomendados:*\n"
            
            for combo in suggestions[:2]:  # Limit to 2 suggestions
                savings = combo['original_price'] - combo['discounted_price']
                text += f"• {combo['suggested_product_name']} - ${combo['discounted_price']:.2f} "
                text += f"(Ahorra ${savings:.2f})\n"
            
            text += "\n💫 ¡Aprovecha estas ofertas especiales!"
            
            return text
            
        except Exception as e:
            self.logger.error(f"Error getting combo suggestions: {e}")
            return None
    
    def generate_contextual_response(self, message: str, customer: Customer) -> Optional[str]:
        """Generate contextual response based on customer history"""
        try:
            # Get customer's recent purchases
            recent_purchases = self.get_customer_recent_purchases(customer.id)
            
            # If customer has purchase history, provide personalized responses
            if recent_purchases:
                # Check if asking about similar products
                if any(word in message for word in ['similar', 'parecido', 'como el', 'igual']):
                    last_purchase = recent_purchases[0]
                    last_product = self.db_manager.get_product(last_purchase['product_id'])
                    
                    if last_product:
                        similar_products = self.find_similar_products(last_product)
                        if similar_products:
                            return self.generate_similar_products_response(similar_products, last_product)
                
                # Check if asking about order status
                if any(word in message for word in ['pedido', 'orden', 'compra', 'estado']):
                    return "Para consultar el estado de tu pedido, por favor proporciona tu número de orden o información de contacto."
            
            # Check for help requests
            if any(word in message for word in ['ayuda', 'help', 'asistencia', 'soporte']):
                return self.get_help_response()
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error generating contextual response: {e}")
            return None
    
    def get_customer_recent_purchases(self, customer_id: int, limit: int = 5) -> List[Dict]:
        """Get customer's recent purchases"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT product_id, created_at, total_amount
                    FROM sales 
                    WHERE customer_phone = (SELECT phone FROM customers WHERE id = ?)
                    ORDER BY created_at DESC
                    LIMIT ?
                ''', (customer_id, limit))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            self.logger.error(f"Error getting customer purchases: {e}")
            return []
    
    def find_similar_products(self, product: Product) -> List[Product]:
        """Find products similar to the given product"""
        try:
            products = self.db_manager.get_all_products(active_only=True)
            similar = []
            
            for p in products:
                if p.id == product.id:
                    continue
                
                # Same category
                if p.category and product.category and p.category == product.category:
                    similar.append(p)
                    continue
                
                # Similar price range (±20%)
                price_diff = abs(p.price - product.price) / product.price
                if price_diff <= 0.2:
                    similar.append(p)
            
            return similar[:3]  # Return top 3 similar products
            
        except Exception as e:
            self.logger.error(f"Error finding similar products: {e}")
            return []
    
    def generate_similar_products_response(self, similar_products: List[Product], reference_product: Product) -> str:
        """Generate response for similar products"""
        try:
            response = f"Productos similares a *{reference_product.name}*:\n\n"
            
            for product in similar_products:
                status = "✅" if product.stock > 0 else "❌"
                response += f"{status} {product.name} - ${product.price:.2f}\n"
            
            response += "\n💬 ¿Te interesa alguno de estos productos?"
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error generating similar products response: {e}")
            return "Tenemos varios productos similares disponibles."
    
    def get_catalog_summary(self) -> Optional[str]:
        """Get a summary of the product catalog"""
        try:
            products = self.db_manager.get_all_products(active_only=True)
            
            if not products:
                return None
            
            # Group by category
            categories = {}
            for product in products:
                category = product.category or 'Otros'
                if category not in categories:
                    categories[category] = 0
                categories[category] += 1
            
            summary = "📋 *Nuestro Catálogo:*\n"
            for category, count in sorted(categories.items()):
                summary += f"📂 {category}: {count} productos\n"
            
            summary += f"\n📊 Total: {len(products)} productos disponibles"
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error getting catalog summary: {e}")
            return None
    
    def get_help_response(self) -> str:
        """Get help response"""
        return """🤖 *¿En qué puedo ayudarte?*

Puedo ayudarte con:
• 📋 Información sobre productos
• 💰 Precios y disponibilidad
• 🚚 Información de envíos
• 💳 Formas de pago
• 🛒 Realizar pedidos

Simplemente escribe lo que necesitas y te ayudo al instante.

Ejemplos:
• "¿Cuánto cuesta el producto X?"
• "¿Tienen audífonos?"
• "¿Cómo puedo pagar?"
• "¿Hacen envíos?"

¡Pregúntame lo que quieras! 😊"""
    
    def get_fallback_response(self, customer: Customer) -> str:
        """Get fallback response when no pattern matches"""
        try:
            # Check if customer has purchased before
            recent_purchases = self.get_customer_recent_purchases(customer.id, 1)
            
            if recent_purchases:
                return """Gracias por tu mensaje. Un momento, estoy revisando tu consulta... 

Mientras tanto, ¿hay algo específico en lo que pueda ayudarte?
• Ver productos
• Consultar precios
• Información de envíos
• Estado de pedidos

💬 Escríbeme tu consulta y te ayudo al instante."""
            else:
                return """¡Hola! Gracias por contactarnos 😊

¿En qué puedo ayudarte hoy?
• 📋 Ver catálogo de productos
• 💰 Consultar precios
• 📦 Información de disponibilidad
• 🚚 Datos de envío

Escríbeme lo que necesitas y te respondo al instante."""
            
        except Exception as e:
            self.logger.error(f"Error getting fallback response: {e}")
            return "Hola, ¿en qué puedo ayudarte? 😊"
    
    def add_custom_response(self, trigger: str, response: str) -> bool:
        """Add custom response pattern"""
        try:
            new_pattern = {"trigger": trigger, "response": response}
            self.response_patterns.append(new_pattern)
            
            # Save to database
            settings = {
                'responses': self.response_patterns,
                'auto_reply': self.auto_reply_enabled,
                'send_catalog': self.send_catalog_enabled,
                'combo_suggestions': self.combo_suggestions_enabled,
                'response_delay': self.response_delay
            }
            
            self.db_manager.save_api_credential('chatbot', 'settings', json.dumps(settings))
            return True
            
        except Exception as e:
            self.logger.error(f"Error adding custom response: {e}")
            return False
    
    def update_settings(self, auto_reply: bool = None, send_catalog: bool = None, 
                       combo_suggestions: bool = None, response_delay: int = None) -> bool:
        """Update response handler settings"""
        try:
            if auto_reply is not None:
                self.auto_reply_enabled = auto_reply
            if send_catalog is not None:
                self.send_catalog_enabled = send_catalog
            if combo_suggestions is not None:
                self.combo_suggestions_enabled = combo_suggestions
            if response_delay is not None:
                self.response_delay = response_delay
            
            # Save to database
            settings = {
                'responses': self.response_patterns,
                'auto_reply': self.auto_reply_enabled,
                'send_catalog': self.send_catalog_enabled,
                'combo_suggestions': self.combo_suggestions_enabled,
                'response_delay': self.response_delay
            }
            
            self.db_manager.save_api_credential('chatbot', 'settings', json.dumps(settings))
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating settings: {e}")
            return False
