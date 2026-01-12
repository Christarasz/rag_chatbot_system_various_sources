"""Custom exceptions for the application"""


class RAGSystemException(Exception):
    """Base exception for RAG system"""
    pass


class PDFProcessingError(RAGSystemException):
    """Exception raised when PDF processing fails"""
    pass


class VectorStoreError(RAGSystemException):
    """Exception raised for vector store operations"""
    pass


class EmbeddingError(RAGSystemException):
    """Exception raised when embedding generation fails"""
    pass


class LLMError(RAGSystemException):
    """Exception raised when LLM call fails"""
    pass


class ConfigurationError(RAGSystemException):
    """Exception raised for configuration issues"""
    pass


class ValidationError(RAGSystemException):
    """Exception raised for validation failures"""
    pass
