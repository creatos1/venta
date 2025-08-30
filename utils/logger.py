"""
Logging utility for the Sales Automation Platform
Provides comprehensive logging configuration and utilities
"""

import os
import logging
import logging.handlers
from datetime import datetime
from pathlib import Path
from typing import Optional

def setup_logging(log_level: str = "INFO", log_dir: str = "logs") -> logging.Logger:
    """
    Setup comprehensive logging for the application
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_dir: Directory to store log files
        
    Returns:
        Configured logger instance
    """
    
    # Create logs directory
    os.makedirs(log_dir, exist_ok=True)
    
    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    
    # Remove existing handlers to avoid duplicates
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        fmt='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)
    
    # Main application log file (rotating)
    main_log_file = os.path.join(log_dir, "sales_automation.log")
    file_handler = logging.handlers.RotatingFileHandler(
        main_log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    logger.addHandler(file_handler)
    
    # Error log file (for errors and critical issues)
    error_log_file = os.path.join(log_dir, "errors.log")
    error_handler = logging.handlers.RotatingFileHandler(
        error_log_file,
        maxBytes=5*1024*1024,  # 5MB
        backupCount=3,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    logger.addHandler(error_handler)
    
    # Performance log file (for timing and performance metrics)
    perf_log_file = os.path.join(log_dir, "performance.log")
    perf_handler = logging.handlers.RotatingFileHandler(
        perf_log_file,
        maxBytes=5*1024*1024,  # 5MB
        backupCount=2,
        encoding='utf-8'
    )
    perf_handler.setLevel(logging.INFO)
    perf_formatter = logging.Formatter(
        fmt='%(asctime)s - PERF - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    perf_handler.setFormatter(perf_formatter)
    
    # Create performance logger
    perf_logger = logging.getLogger('performance')
    perf_logger.addHandler(perf_handler)
    perf_logger.setLevel(logging.INFO)
    perf_logger.propagate = False
    
    # API activity log file (for API calls and responses)
    api_log_file = os.path.join(log_dir, "api_activity.log")
    api_handler = logging.handlers.RotatingFileHandler(
        api_log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=3,
        encoding='utf-8'
    )
    api_handler.setLevel(logging.INFO)
    api_formatter = logging.Formatter(
        fmt='%(asctime)s - API - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    api_handler.setFormatter(api_formatter)
    
    # Create API logger
    api_logger = logging.getLogger('api')
    api_logger.addHandler(api_handler)
    api_logger.setLevel(logging.INFO)
    api_logger.propagate = False
    
    # Database activity log file
    db_log_file = os.path.join(log_dir, "database.log")
    db_handler = logging.handlers.RotatingFileHandler(
        db_log_file,
        maxBytes=5*1024*1024,  # 5MB
        backupCount=2,
        encoding='utf-8'
    )
    db_handler.setLevel(logging.DEBUG)
    db_formatter = logging.Formatter(
        fmt='%(asctime)s - DB - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    db_handler.setFormatter(db_formatter)
    
    # Create database logger
    db_logger = logging.getLogger('database')
    db_logger.addHandler(db_handler)
    db_logger.setLevel(logging.DEBUG)
    db_logger.propagate = False
    
    # Chatbot activity log file
    chatbot_log_file = os.path.join(log_dir, "chatbot.log")
    chatbot_handler = logging.handlers.RotatingFileHandler(
        chatbot_log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=3,
        encoding='utf-8'
    )
    chatbot_handler.setLevel(logging.INFO)
    chatbot_formatter = logging.Formatter(
        fmt='%(asctime)s - BOT - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    chatbot_handler.setFormatter(chatbot_formatter)
    
    # Create chatbot logger
    chatbot_logger = logging.getLogger('chatbot')
    chatbot_logger.addHandler(chatbot_handler)
    chatbot_logger.setLevel(logging.INFO)
    chatbot_logger.propagate = False
    
    # Automation log file (for scheduled tasks and automation)
    automation_log_file = os.path.join(log_dir, "automation.log")
    automation_handler = logging.handlers.RotatingFileHandler(
        automation_log_file,
        maxBytes=5*1024*1024,  # 5MB
        backupCount=2,
        encoding='utf-8'
    )
    automation_handler.setLevel(logging.INFO)
    automation_formatter = logging.Formatter(
        fmt='%(asctime)s - AUTO - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    automation_handler.setFormatter(automation_formatter)
    
    # Create automation logger
    automation_logger = logging.getLogger('automation')
    automation_logger.addHandler(automation_handler)
    automation_logger.setLevel(logging.INFO)
    automation_logger.propagate = False
    
    # Set up third-party library logging levels
    logging.getLogger('requests').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('selenium').setLevel(logging.WARNING)
    logging.getLogger('matplotlib').setLevel(logging.WARNING)
    logging.getLogger('PIL').setLevel(logging.WARNING)
    
    # Log startup message
    logger.info("="*60)
    logger.info("Sales Automation Platform - Logging System Initialized")
    logger.info(f"Log Level: {log_level}")
    logger.info(f"Log Directory: {os.path.abspath(log_dir)}")
    logger.info("="*60)
    
    return logger

class PerformanceLogger:
    """Utility class for performance logging"""
    
    def __init__(self):
        self.logger = logging.getLogger('performance')
        self.start_times = {}
    
    def start_timer(self, operation_name: str):
        """Start timing an operation"""
        self.start_times[operation_name] = datetime.now()
        self.logger.info(f"Started: {operation_name}")
    
    def end_timer(self, operation_name: str, additional_info: str = ""):
        """End timing an operation and log duration"""
        if operation_name in self.start_times:
            start_time = self.start_times[operation_name]
            duration = (datetime.now() - start_time).total_seconds()
            
            info_str = f" - {additional_info}" if additional_info else ""
            self.logger.info(f"Completed: {operation_name} in {duration:.3f}s{info_str}")
            
            del self.start_times[operation_name]
        else:
            self.logger.warning(f"Timer not found for operation: {operation_name}")
    
    def log_metric(self, metric_name: str, value: any, unit: str = ""):
        """Log a performance metric"""
        unit_str = f" {unit}" if unit else ""
        self.logger.info(f"Metric: {metric_name} = {value}{unit_str}")

class APILogger:
    """Utility class for API activity logging"""
    
    def __init__(self, service_name: str):
        self.logger = logging.getLogger('api')
        self.service_name = service_name
    
    def log_request(self, method: str, url: str, headers: dict = None, payload: dict = None):
        """Log API request"""
        headers_str = f" Headers: {headers}" if headers else ""
        payload_str = f" Payload: {payload}" if payload else ""
        self.logger.info(f"[{self.service_name}] REQUEST {method} {url}{headers_str}{payload_str}")
    
    def log_response(self, status_code: int, response_data: any = None, duration: float = None):
        """Log API response"""
        duration_str = f" ({duration:.3f}s)" if duration else ""
        response_str = f" Data: {response_data}" if response_data else ""
        self.logger.info(f"[{self.service_name}] RESPONSE {status_code}{duration_str}{response_str}")
    
    def log_error(self, error_message: str, error_details: str = None):
        """Log API error"""
        details_str = f" Details: {error_details}" if error_details else ""
        self.logger.error(f"[{self.service_name}] ERROR {error_message}{details_str}")

class DatabaseLogger:
    """Utility class for database activity logging"""
    
    def __init__(self):
        self.logger = logging.getLogger('database')
    
    def log_query(self, query: str, params: tuple = None, execution_time: float = None):
        """Log database query"""
        params_str = f" Params: {params}" if params else ""
        time_str = f" ({execution_time:.3f}s)" if execution_time else ""
        self.logger.debug(f"QUERY: {query}{params_str}{time_str}")
    
    def log_transaction(self, operation: str, table: str, record_count: int = 1):
        """Log database transaction"""
        self.logger.info(f"TRANSACTION: {operation} {record_count} record(s) in {table}")
    
    def log_backup(self, backup_path: str, size_mb: float):
        """Log database backup"""
        self.logger.info(f"BACKUP: Created backup at {backup_path} ({size_mb:.2f} MB)")
    
    def log_restore(self, restore_path: str):
        """Log database restore"""
        self.logger.info(f"RESTORE: Restored database from {restore_path}")

class ChatbotLogger:
    """Utility class for chatbot activity logging"""
    
    def __init__(self, platform: str):
        self.logger = logging.getLogger('chatbot')
        self.platform = platform.upper()
    
    def log_incoming_message(self, user_id: str, message_type: str, content_preview: str):
        """Log incoming message"""
        preview = content_preview[:50] + "..." if len(content_preview) > 50 else content_preview
        self.logger.info(f"[{self.platform}] INCOMING from {user_id}: {message_type} - {preview}")
    
    def log_outgoing_message(self, user_id: str, message_type: str, content_preview: str):
        """Log outgoing message"""
        preview = content_preview[:50] + "..." if len(content_preview) > 50 else content_preview
        self.logger.info(f"[{self.platform}] OUTGOING to {user_id}: {message_type} - {preview}")
    
    def log_user_action(self, user_id: str, action: str, details: str = None):
        """Log user action"""
        details_str = f" - {details}" if details else ""
        self.logger.info(f"[{self.platform}] USER_ACTION {user_id}: {action}{details_str}")
    
    def log_bot_error(self, error_type: str, error_message: str, user_id: str = None):
        """Log bot error"""
        user_str = f" (User: {user_id})" if user_id else ""
        self.logger.error(f"[{self.platform}] BOT_ERROR {error_type}: {error_message}{user_str}")

class AutomationLogger:
    """Utility class for automation activity logging"""
    
    def __init__(self):
        self.logger = logging.getLogger('automation')
    
    def log_scheduled_task(self, task_name: str, status: str, details: str = None):
        """Log scheduled task execution"""
        details_str = f" - {details}" if details else ""
        self.logger.info(f"SCHEDULED_TASK {task_name}: {status}{details_str}")
    
    def log_posting_activity(self, platform: str, product_name: str, status: str, details: str = None):
        """Log posting activity"""
        details_str = f" - {details}" if details else ""
        self.logger.info(f"POSTING [{platform}] {product_name}: {status}{details_str}")
    
    def log_combo_suggestion(self, customer_id: str, trigger_product: str, suggested_products: list):
        """Log combo suggestion activity"""
        products_str = ", ".join(suggested_products[:3])  # First 3 products
        self.logger.info(f"COMBO_SUGGESTION Customer {customer_id}: {trigger_product} -> [{products_str}]")

def get_log_stats(log_dir: str = "logs") -> dict:
    """Get statistics about log files"""
    try:
        stats = {}
        log_path = Path(log_dir)
        
        if not log_path.exists():
            return {'error': 'Log directory does not exist'}
        
        for log_file in log_path.glob("*.log"):
            file_stats = log_file.stat()
            stats[log_file.name] = {
                'size_mb': round(file_stats.st_size / (1024 * 1024), 2),
                'modified': datetime.fromtimestamp(file_stats.st_mtime).isoformat(),
                'lines': count_lines_in_file(str(log_file))
            }
        
        return stats
    except Exception as e:
        return {'error': str(e)}

def count_lines_in_file(file_path: str) -> int:
    """Count lines in a file efficiently"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return sum(1 for _ in f)
    except Exception:
        return 0

def cleanup_old_logs(log_dir: str = "logs", days_to_keep: int = 30):
    """Clean up old log files"""
    try:
        log_path = Path(log_dir)
        cutoff_time = datetime.now().timestamp() - (days_to_keep * 24 * 60 * 60)
        
        deleted_files = []
        for log_file in log_path.glob("*.log.*"):  # Rotated log files
            if log_file.stat().st_mtime < cutoff_time:
                log_file.unlink()
                deleted_files.append(log_file.name)
        
        logger = logging.getLogger(__name__)
        if deleted_files:
            logger.info(f"Cleaned up {len(deleted_files)} old log files")
        
        return deleted_files
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Error cleaning up logs: {e}")
        return []

def set_log_level(level: str, logger_name: Optional[str] = None):
    """Dynamically change log level"""
    try:
        if logger_name:
            logger = logging.getLogger(logger_name)
        else:
            logger = logging.getLogger()
        
        logger.setLevel(getattr(logging, level.upper()))
        logger.info(f"Log level changed to {level.upper()}")
    except Exception as e:
        print(f"Error setting log level: {e}")

def create_session_logger(session_id: str, log_dir: str = "logs/sessions") -> logging.Logger:
    """Create a session-specific logger for detailed debugging"""
    try:
        os.makedirs(log_dir, exist_ok=True)
        
        logger_name = f"session_{session_id}"
        logger = logging.getLogger(logger_name)
        
        # Remove existing handlers
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # Create session log file
        log_file = os.path.join(log_dir, f"session_{session_id}.log")
        handler = logging.FileHandler(log_file, encoding='utf-8')
        handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            fmt='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        
        logger.info(f"Session logger created for session: {session_id}")
        return logger
    except Exception as e:
        print(f"Error creating session logger: {e}")
        return logging.getLogger()
