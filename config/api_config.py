"""
API Configuration management for the Sales Automation Platform
Handles storage and retrieval of API credentials and settings
"""

import os
import json
import logging
from typing import Dict, Any, Optional
from cryptography.fernet import Fernet
import base64
from pathlib import Path

class APIConfig:
    """Manages API credentials and configuration"""
    
    def __init__(self, config_file: str = "config/api_credentials.json"):
        self.config_file = config_file
        self.logger = logging.getLogger(__name__)
        
        # Ensure config directory exists
        os.makedirs(os.path.dirname(config_file), exist_ok=True)
        
        # Initialize encryption key
        self.encryption_key = self._get_or_create_encryption_key()
        self.cipher = Fernet(self.encryption_key)
        
        # Load existing config or create new
        self.config = self._load_config()
    
    def _get_or_create_encryption_key(self) -> bytes:
        """Get or create encryption key for sensitive data"""
        key_file = "config/encryption.key"
        
        try:
            if os.path.exists(key_file):
                with open(key_file, 'rb') as f:
                    return f.read()
            else:
                # Generate new key
                key = Fernet.generate_key()
                with open(key_file, 'wb') as f:
                    f.write(key)
                return key
        except Exception as e:
            self.logger.error(f"Error handling encryption key: {e}")
            # Fallback to a simple key (not recommended for production)
            return base64.urlsafe_b64encode(b"SalesAutomationPlatform2024Key!".ljust(32)[:32])
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # Create default config structure
                default_config = {
                    "whatsapp": {
                        "token": "",
                        "phone_id": "",
                        "verify_token": "",
                        "webhook_url": ""
                    },
                    "telegram": {
                        "token": "",
                        "username": "",
                        "webhook_url": ""
                    },
                    "facebook": {
                        "token": "",
                        "page_id": "",
                        "app_id": "",
                        "app_secret": ""
                    },
                    "general": {
                        "encryption_enabled": True,
                        "auto_backup": False,
                        "log_level": "INFO"
                    }
                }
                self._save_config(default_config)
                return default_config
        except Exception as e:
            self.logger.error(f"Error loading config: {e}")
            return {}
    
    def _save_config(self, config: Dict[str, Any] = None) -> bool:
        """Save configuration to file"""
        try:
            config_to_save = config or self.config
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_to_save, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"Error saving config: {e}")
            return False
    
    def _encrypt_value(self, value: str) -> str:
        """Encrypt a sensitive value"""
        if not value or not self.config.get('general', {}).get('encryption_enabled', True):
            return value
        
        try:
            encrypted = self.cipher.encrypt(value.encode())
            return base64.urlsafe_b64encode(encrypted).decode()
        except Exception as e:
            self.logger.error(f"Error encrypting value: {e}")
            return value
    
    def _decrypt_value(self, encrypted_value: str) -> str:
        """Decrypt a sensitive value"""
        if not encrypted_value or not self.config.get('general', {}).get('encryption_enabled', True):
            return encrypted_value
        
        try:
            # Check if value is already decrypted (plain text)
            if not encrypted_value.endswith('=') and len(encrypted_value) < 50:
                return encrypted_value
            
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_value.encode())
            decrypted = self.cipher.decrypt(encrypted_bytes)
            return decrypted.decode()
        except Exception as e:
            self.logger.warning(f"Could not decrypt value, returning as-is: {e}")
            return encrypted_value
    
    # WhatsApp Business API methods
    def get_whatsapp_token(self) -> str:
        """Get WhatsApp Business API token"""
        token = self.config.get('whatsapp', {}).get('token', '')
        if token:
            return self._decrypt_value(token)
        return os.getenv('WHATSAPP_TOKEN', 'your_whatsapp_token')
    
    def save_whatsapp_token(self, token: str) -> bool:
        """Save WhatsApp Business API token"""
        try:
            if 'whatsapp' not in self.config:
                self.config['whatsapp'] = {}
            self.config['whatsapp']['token'] = self._encrypt_value(token)
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error saving WhatsApp token: {e}")
            return False
    
    def get_whatsapp_phone_id(self) -> str:
        """Get WhatsApp phone number ID"""
        phone_id = self.config.get('whatsapp', {}).get('phone_id', '')
        if phone_id:
            return phone_id
        return os.getenv('WHATSAPP_PHONE_ID', '')
    
    def save_whatsapp_phone_id(self, phone_id: str) -> bool:
        """Save WhatsApp phone number ID"""
        try:
            if 'whatsapp' not in self.config:
                self.config['whatsapp'] = {}
            self.config['whatsapp']['phone_id'] = phone_id
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error saving WhatsApp phone ID: {e}")
            return False
    
    def get_whatsapp_verify_token(self) -> str:
        """Get WhatsApp webhook verify token"""
        token = self.config.get('whatsapp', {}).get('verify_token', '')
        if token:
            return token
        return os.getenv('WHATSAPP_VERIFY_TOKEN', 'sales_automation_verify_2024')
    
    def save_whatsapp_verify_token(self, verify_token: str) -> bool:
        """Save WhatsApp webhook verify token"""
        try:
            if 'whatsapp' not in self.config:
                self.config['whatsapp'] = {}
            self.config['whatsapp']['verify_token'] = verify_token
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error saving WhatsApp verify token: {e}")
            return False
    
    # Telegram Bot API methods
    def get_telegram_token(self) -> str:
        """Get Telegram bot token"""
        token = self.config.get('telegram', {}).get('token', '')
        if token:
            return self._decrypt_value(token)
        return os.getenv('TELEGRAM_TOKEN', 'your_telegram_token')
    
    def save_telegram_token(self, token: str) -> bool:
        """Save Telegram bot token"""
        try:
            if 'telegram' not in self.config:
                self.config['telegram'] = {}
            self.config['telegram']['token'] = self._encrypt_value(token)
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error saving Telegram token: {e}")
            return False
    
    def get_telegram_username(self) -> str:
        """Get Telegram bot username"""
        username = self.config.get('telegram', {}).get('username', '')
        if username:
            return username
        return os.getenv('TELEGRAM_USERNAME', '')
    
    def save_telegram_username(self, username: str) -> bool:
        """Save Telegram bot username"""
        try:
            if 'telegram' not in self.config:
                self.config['telegram'] = {}
            self.config['telegram']['username'] = username
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error saving Telegram username: {e}")
            return False
    
    # Facebook Graph API methods
    def get_facebook_token(self) -> str:
        """Get Facebook Graph API access token"""
        token = self.config.get('facebook', {}).get('token', '')
        if token:
            return self._decrypt_value(token)
        return os.getenv('FACEBOOK_TOKEN', 'your_facebook_token')
    
    def save_facebook_token(self, token: str) -> bool:
        """Save Facebook Graph API access token"""
        try:
            if 'facebook' not in self.config:
                self.config['facebook'] = {}
            self.config['facebook']['token'] = self._encrypt_value(token)
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error saving Facebook token: {e}")
            return False
    
    def get_facebook_page_id(self) -> str:
        """Get Facebook page ID"""
        page_id = self.config.get('facebook', {}).get('page_id', '')
        if page_id:
            return page_id
        return os.getenv('FACEBOOK_PAGE_ID', '')
    
    def save_facebook_page_id(self, page_id: str) -> bool:
        """Save Facebook page ID"""
        try:
            if 'facebook' not in self.config:
                self.config['facebook'] = {}
            self.config['facebook']['page_id'] = page_id
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error saving Facebook page ID: {e}")
            return False
    
    def get_facebook_app_id(self) -> str:
        """Get Facebook app ID"""
        app_id = self.config.get('facebook', {}).get('app_id', '')
        if app_id:
            return app_id
        return os.getenv('FACEBOOK_APP_ID', '')
    
    def get_facebook_app_secret(self) -> str:
        """Get Facebook app secret"""
        app_secret = self.config.get('facebook', {}).get('app_secret', '')
        if app_secret:
            return self._decrypt_value(app_secret)
        return os.getenv('FACEBOOK_APP_SECRET', '')
    
    # General configuration methods
    def get_webhook_base_url(self) -> str:
        """Get base URL for webhooks"""
        return os.getenv('WEBHOOK_BASE_URL', 'https://your-domain.com')
    
    def get_log_level(self) -> str:
        """Get logging level"""
        return self.config.get('general', {}).get('log_level', 'INFO')
    
    def set_log_level(self, level: str) -> bool:
        """Set logging level"""
        try:
            if 'general' not in self.config:
                self.config['general'] = {}
            self.config['general']['log_level'] = level.upper()
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error setting log level: {e}")
            return False
    
    def is_auto_backup_enabled(self) -> bool:
        """Check if auto backup is enabled"""
        return self.config.get('general', {}).get('auto_backup', False)
    
    def set_auto_backup(self, enabled: bool) -> bool:
        """Enable/disable auto backup"""
        try:
            if 'general' not in self.config:
                self.config['general'] = {}
            self.config['general']['auto_backup'] = enabled
            return self._save_config()
        except Exception as e:
            self.logger.error(f"Error setting auto backup: {e}")
            return False
    
    def get_all_config(self) -> Dict[str, Any]:
        """Get all configuration (with sensitive data masked)"""
        try:
            masked_config = json.loads(json.dumps(self.config))  # Deep copy
            
            # Mask sensitive fields
            sensitive_fields = ['token', 'app_secret']
            for service in ['whatsapp', 'telegram', 'facebook']:
                if service in masked_config:
                    for field in sensitive_fields:
                        if field in masked_config[service] and masked_config[service][field]:
                            value = masked_config[service][field]
                            if len(value) > 8:
                                masked_config[service][field] = value[:4] + '*' * (len(value) - 8) + value[-4:]
                            else:
                                masked_config[service][field] = '*' * len(value)
            
            return masked_config
        except Exception as e:
            self.logger.error(f"Error getting config: {e}")
            return {}
    
    def validate_credentials(self) -> Dict[str, Dict[str, bool]]:
        """Validate all API credentials"""
        validation_results = {
            'whatsapp': {
                'token': bool(self.get_whatsapp_token() and self.get_whatsapp_token() != 'your_whatsapp_token'),
                'phone_id': bool(self.get_whatsapp_phone_id()),
                'verify_token': bool(self.get_whatsapp_verify_token())
            },
            'telegram': {
                'token': bool(self.get_telegram_token() and self.get_telegram_token() != 'your_telegram_token'),
                'username': bool(self.get_telegram_username())
            },
            'facebook': {
                'token': bool(self.get_facebook_token() and self.get_facebook_token() != 'your_facebook_token'),
                'page_id': bool(self.get_facebook_page_id())
            }
        }
        
        return validation_results
    
    def export_config(self, export_path: str, include_sensitive: bool = False) -> bool:
        """Export configuration to file"""
        try:
            if include_sensitive:
                export_data = self.config
            else:
                export_data = self.get_all_config()  # Masked version
            
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Configuration exported to {export_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting config: {e}")
            return False
    
    def import_config(self, import_path: str, merge: bool = True) -> bool:
        """Import configuration from file"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
            
            if merge:
                # Merge with existing config
                for section, values in imported_config.items():
                    if section not in self.config:
                        self.config[section] = {}
                    if isinstance(values, dict):
                        self.config[section].update(values)
                    else:
                        self.config[section] = values
            else:
                # Replace entire config
                self.config = imported_config
            
            success = self._save_config()
            if success:
                self.logger.info(f"Configuration imported from {import_path}")
            return success
        except Exception as e:
            self.logger.error(f"Error importing config: {e}")
            return False
    
    def reset_config(self) -> bool:
        """Reset configuration to defaults"""
        try:
            if os.path.exists(self.config_file):
                os.remove(self.config_file)
            
            self.config = self._load_config()  # Reload defaults
            self.logger.info("Configuration reset to defaults")
            return True
        except Exception as e:
            self.logger.error(f"Error resetting config: {e}")
            return False
    
    def get_config_status(self) -> Dict[str, Any]:
        """Get configuration status and health"""
        try:
            validation = self.validate_credentials()
            
            status = {
                'config_file_exists': os.path.exists(self.config_file),
                'config_file_size': os.path.getsize(self.config_file) if os.path.exists(self.config_file) else 0,
                'encryption_enabled': self.config.get('general', {}).get('encryption_enabled', True),
                'services_configured': {
                    'whatsapp': any(validation['whatsapp'].values()),
                    'telegram': any(validation['telegram'].values()),
                    'facebook': any(validation['facebook'].values())
                },
                'last_modified': os.path.getmtime(self.config_file) if os.path.exists(self.config_file) else None
            }
            
            return status
        except Exception as e:
            self.logger.error(f"Error getting config status: {e}")
            return {'error': str(e)}
