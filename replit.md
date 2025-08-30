# Sales Automation Platform

## Overview

A comprehensive desktop application built with Python and Tkinter that automates sales operations across multiple platforms. The system provides product management, automated posting to Facebook Marketplace, WhatsApp Business integration, intelligent chatbots, combo suggestion engine, and detailed analytics. It's designed as a complete sales automation solution for small to medium businesses looking to streamline their multi-platform sales operations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Desktop Application Framework
- **GUI Framework**: Tkinter-based desktop application with tabbed interface
- **Main Window Structure**: Multi-tab interface including Products, Posting Automation, Chatbot Management, Analytics, and Settings
- **Threading Model**: Uses Python threading for concurrent operations (scheduler, automation tasks, GUI responsiveness)

### Data Storage Architecture
- **Database Engine**: SQLite with custom DatabaseManager class providing connection pooling and transaction management
- **Data Models**: Dataclass-based models (Product, Sale, Customer, ComboRule, PostingSchedule, ChatMessage, APICredential)
- **Backup System**: Comprehensive backup and restore functionality with retention policies for daily, weekly, and monthly backups

### Automation Engine
- **Scheduler**: Central scheduler using the `schedule` library for time-based automation tasks
- **Facebook Integration**: Selenium-based automation for Facebook Marketplace posting with Chrome WebDriver
- **WhatsApp Business API**: Integration with WhatsApp Business Cloud API for automated messaging
- **Posting Management**: Scheduled posting system with customizable timing and content templates

### Chatbot System
- **Multi-Platform Support**: WhatsApp and Telegram bot implementations
- **Response Handler**: Intelligent response generation based on pattern matching and context
- **Webhook Architecture**: Flask-based webhook server for real-time message handling
- **Customer Management**: Automatic customer profile creation and conversation tracking

### Analytics and Intelligence
- **Sales Analytics**: Comprehensive sales reporting with period comparisons and trend analysis
- **Combo Engine**: AI-driven product recommendation system using purchase pattern analysis
- **Performance Metrics**: Real-time tracking of sales performance, customer engagement, and automation effectiveness
- **Data Visualization**: Matplotlib integration for charts and graphs within the desktop interface

### Security and Configuration
- **API Credential Management**: Encrypted storage of API keys and sensitive configuration using Fernet encryption
- **Configuration System**: JSON-based configuration with environment-specific settings
- **Logging System**: Multi-level logging with file rotation and comprehensive error tracking

## External Dependencies

### Core Dependencies
- **tkinter**: Desktop GUI framework (Python standard library)
- **sqlite3**: Database engine (Python standard library)
- **threading**: Concurrency support (Python standard library)
- **schedule**: Task scheduling library

### Automation Dependencies
- **selenium**: Web automation for Facebook Marketplace posting
- **requests**: HTTP client for API communications
- **flask**: Webhook server for chatbot integrations

### Data and Analytics
- **matplotlib**: Chart and graph generation for analytics
- **pandas**: Data manipulation and analysis
- **numpy**: Numerical computing support

### Security and Utilities
- **cryptography**: Encryption for sensitive data storage using Fernet
- **pathlib**: Modern path handling (Python standard library)

### API Integrations
- **WhatsApp Business Cloud API**: For automated messaging and chatbot functionality
- **Telegram Bot API**: For Telegram chatbot implementation
- **Facebook Graph API**: For Facebook Marketplace automation (via Selenium)

### Optional Dependencies
- **Chrome WebDriver**: Required for Facebook automation (managed by Selenium)
- **Chrome Browser**: Required for Facebook Marketplace posting automation

The application is designed to be self-contained with minimal external service dependencies, using local SQLite storage and file-based configuration while providing robust integration capabilities with major social media and messaging platforms.