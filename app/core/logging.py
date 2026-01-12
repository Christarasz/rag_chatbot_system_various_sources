"""Logging configuration for the application"""
import logging
import sys
from config.settings import LOG_LEVEL, LOG_FORMAT


def setup_logging():
    """Configure logging for the application"""
    
    # Create logger
    logger = logging.getLogger("rag_chatbot")
    logger.setLevel(LOG_LEVEL)
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(LOG_LEVEL)
    
    # Formatter
    formatter = logging.Formatter(LOG_FORMAT)
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    return logger


# Create global logger instance
logger = setup_logging()


def get_logger(name: str = None) -> logging.Logger:
    """
    Get a logger instance
    
    Args:
        name: Optional name for the logger. If None, returns root logger.
        
    Returns:
        Logger instance
    """
    if name:
        return logging.getLogger(f"rag_chatbot.{name}")
    return logging.getLogger("rag_chatbot")
