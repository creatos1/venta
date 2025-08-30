"""
Database models for the Sales Automation Platform
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
import json

@dataclass
class Product:
    """Product model"""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    price: float = 0.0
    cost: float = 0.0
    stock: int = 0
    category: str = ""
    image_url: str = ""
    active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'cost': self.cost,
            'stock': self.stock,
            'category': self.category,
            'image_url': self.image_url,
            'active': self.active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

@dataclass
class Sale:
    """Sale model"""
    id: Optional[int] = None
    product_id: int = 0
    customer_name: str = ""
    customer_phone: str = ""
    customer_email: str = ""
    quantity: int = 1
    unit_price: float = 0.0
    total_amount: float = 0.0
    platform: str = ""  # facebook, whatsapp, telegram, manual
    status: str = "pending"  # pending, confirmed, shipped, delivered, cancelled
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'customer_name': self.customer_name,
            'customer_phone': self.customer_phone,
            'customer_email': self.customer_email,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_amount': self.total_amount,
            'platform': self.platform,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

@dataclass
class ComboRule:
    """Combo rule model for dynamic suggestions"""
    id: Optional[int] = None
    trigger_product_id: int = 0
    suggested_product_id: int = 0
    discount_percentage: float = 0.0
    rule_name: str = ""
    active: bool = True
    created_at: Optional[datetime] = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'trigger_product_id': self.trigger_product_id,
            'suggested_product_id': self.suggested_product_id,
            'discount_percentage': self.discount_percentage,
            'rule_name': self.rule_name,
            'active': self.active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

@dataclass
class PostingSchedule:
    """Posting schedule model"""
    id: Optional[int] = None
    product_id: int = 0
    platform: str = ""  # facebook, whatsapp_groups
    scheduled_time: Optional[datetime] = None
    message_template: str = ""
    target_groups: str = ""  # JSON string of group IDs
    status: str = "pending"  # pending, posted, failed
    last_posted: Optional[datetime] = None
    created_at: Optional[datetime] = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'platform': self.platform,
            'scheduled_time': self.scheduled_time.isoformat() if self.scheduled_time else None,
            'message_template': self.message_template,
            'target_groups': self.target_groups,
            'status': self.status,
            'last_posted': self.last_posted.isoformat() if self.last_posted else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

@dataclass
class Customer:
    """Customer model"""
    id: Optional[int] = None
    name: str = ""
    phone: str = ""
    email: str = ""
    platform: str = ""  # facebook, whatsapp, telegram
    platform_id: str = ""
    last_interaction: Optional[datetime] = None
    total_purchases: float = 0.0
    notes: str = ""
    created_at: Optional[datetime] = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'platform': self.platform,
            'platform_id': self.platform_id,
            'last_interaction': self.last_interaction.isoformat() if self.last_interaction else None,
            'total_purchases': self.total_purchases,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

@dataclass
class ChatMessage:
    """Chat message model"""
    id: Optional[int] = None
    customer_id: int = 0
    platform: str = ""
    message_type: str = "text"  # text, image, audio, document
    content: str = ""
    is_from_customer: bool = True
    timestamp: Optional[datetime] = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'platform': self.platform,
            'message_type': self.message_type,
            'content': self.content,
            'is_from_customer': self.is_from_customer,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

@dataclass
class APICredential:
    """API credential model"""
    id: Optional[int] = None
    service_name: str = ""
    credential_key: str = ""
    credential_value: str = ""
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'service_name': self.service_name,
            'credential_key': self.credential_key,
            'credential_value': self.credential_value,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
