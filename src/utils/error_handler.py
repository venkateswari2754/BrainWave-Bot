"""
Error Handling Module for BrainWave Bot
Provides comprehensive error handling, validation, and recovery mechanisms
for Pinecone, OpenAI, and general application errors.
"""

import logging
from enum import Enum
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import traceback

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ErrorType(Enum):
    """Enumeration of error types in the system."""
    # Input errors
    INVALID_INPUT = "invalid_input"
    EMPTY_INPUT = "empty_input"
    UNSUPPORTED_FORMAT = "unsupported_format"
    
    # Pinecone errors
    PINECONE_CONNECTION = "pinecone_connection"
    PINECONE_RETRIEVAL = "pinecone_retrieval"
    PINECONE_TIMEOUT = "pinecone_timeout"
    PINECONE_INDEX_NOT_FOUND = "pinecone_index_not_found"
    
    # OpenAI errors
    OPENAI_API = "openai_api"
    OPENAI_TIMEOUT = "openai_timeout"
    OPENAI_RATE_LIMIT = "openai_rate_limit"
    OPENAI_INVALID_KEY = "openai_invalid_key"
    
    # Embedding errors
    EMBEDDING_FAILED = "embedding_failed"
    EMBEDDING_TIMEOUT = "embedding_timeout"
    
    # General errors
    UNKNOWN = "unknown"
    UNAUTHORIZED = "unauthorized"
    SERVICE_UNAVAILABLE = "service_unavailable"


@dataclass
class ErrorContext:
    """Context information for an error."""
    error_type: ErrorType
    message: str
    user_id: Optional[str] = None
    namespace: Optional[str] = None
    timestamp: str = None
    error_details: Optional[Dict[str, Any]] = None
    retry_count: int = 0
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()


class BrainWaveException(Exception):
    """Base exception for BrainWave Bot."""
    
    def __init__(self, error_type: ErrorType, message: str, details: Optional[Dict] = None):
        self.error_type = error_type
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class InputValidationError(BrainWaveException):
    """Raised when input validation fails."""
    pass


class PineconeError(BrainWaveException):
    """Raised when Pinecone operations fail."""
    pass


class OpenAIError(BrainWaveException):
    """Raised when OpenAI operations fail."""
    pass


class EmbeddingError(BrainWaveException):
    """Raised when embedding generation fails."""
    pass


class ErrorHandler:
    """
    Centralized error handling and recovery manager.
    Handles different error types with appropriate fallback strategies.
    """
    
    # Fallback responses for different error scenarios
    FALLBACK_RESPONSES = {
        ErrorType.INVALID_INPUT: "I didn't understand that. Please send a clear question or use /help for commands.",
        ErrorType.EMPTY_INPUT: "Please send a message or question. Use /help to see available commands.",
        ErrorType.UNSUPPORTED_FORMAT: "I can only process text messages. Please send a text query.",
        ErrorType.PINECONE_CONNECTION: "I'm having trouble connecting to the knowledge base. Please try again in a moment.",
        ErrorType.PINECONE_RETRIEVAL: "Sorry! I cannot find the relevant information in the knowledge base.",
        ErrorType.PINECONE_TIMEOUT: "The search is taking longer than expected. Please try again.",
        ErrorType.PINECONE_INDEX_NOT_FOUND: "The selected knowledge base is not available. Please try another.",
        ErrorType.OPENAI_API: "I'm experiencing temporary issues. Please try again shortly.",
        ErrorType.OPENAI_TIMEOUT: "My response is taking longer than usual. Please try again.",
        ErrorType.OPENAI_RATE_LIMIT: "I'm currently busy. Please wait a moment before asking again.",
        ErrorType.OPENAI_INVALID_KEY: "Configuration error. Please contact the administrator.",
        ErrorType.EMBEDDING_FAILED: "Failed to process your query. Please try again.",
        ErrorType.EMBEDDING_TIMEOUT: "Query processing took too long. Please try a shorter question.",
        ErrorType.UNAUTHORIZED: "You don't have permission to access this. Contact support.",
        ErrorType.SERVICE_UNAVAILABLE: "The service is temporarily unavailable. Please try later.",
        ErrorType.UNKNOWN: "An unexpected error occurred. Please try again or contact support.",
    }
    
    # Retry configuration
    RETRY_STRATEGIES = {
        ErrorType.PINECONE_TIMEOUT: {"max_retries": 3, "backoff": 1.5},
        ErrorType.OPENAI_TIMEOUT: {"max_retries": 2, "backoff": 2.0},
        ErrorType.EMBEDDING_TIMEOUT: {"max_retries": 2, "backoff": 1.5},
        ErrorType.OPENAI_RATE_LIMIT: {"max_retries": 3, "backoff": 5.0},
        ErrorType.SERVICE_UNAVAILABLE: {"max_retries": 3, "backoff": 2.0},
    }
    
    def __init__(self):
        self.error_log = []
        self.logger = logger
    
    @staticmethod
    def validate_input(user_input: str, min_length: int = 1, max_length: int = 2000) -> Tuple[bool, Optional[str]]:
        """
        Validate user input.
        
        Args:
            user_input: Raw user input
            min_length: Minimum input length
            max_length: Maximum input length
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not user_input:
            return False, "empty_input"
        
        if isinstance(user_input, str):
            user_input = user_input.strip()
        
        if not user_input:
            return False, "empty_input"
        
        if len(user_input) < min_length:
            return False, "invalid_input"
        
        if len(user_input) > max_length:
            return False, "invalid_input"
        
        return True, None
    
    @staticmethod
    def validate_namespace(namespace: str, valid_namespaces: list) -> Tuple[bool, Optional[str]]:
        """
        Validate namespace exists and is valid.
        
        Args:
            namespace: Namespace to validate
            valid_namespaces: List of valid namespaces
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not namespace:
            return False, "empty_namespace"
        
        if namespace not in valid_namespaces:
            return False, "invalid_namespace"
        
        return True, None
    
    def handle_error(
        self,
        error: Exception,
        error_type: ErrorType,
        context: Optional[ErrorContext] = None
    ) -> Dict[str, Any]:
        """
        Handle an error with appropriate logging and fallback response.
        
        Args:
            error: The exception that occurred
            error_type: Type of error
            context: Optional error context
            
        Returns:
            Error response dictionary
        """
        error_details = {
            "type": error_type.value,
            "message": str(error),
            "timestamp": datetime.now().isoformat(),
            "traceback": traceback.format_exc()
        }
        
        # Log error
        self.logger.error(f"Error [{error_type.value}]: {str(error)}", extra=error_details)
        
        # Store in error log
        if context:
            context.error_details = error_details
            self.error_log.append(context)
        
        # Determine if retryable
        is_retryable = error_type in self.RETRY_STRATEGIES
        
        # Get fallback response
        fallback = self.FALLBACK_RESPONSES.get(error_type, self.FALLBACK_RESPONSES[ErrorType.UNKNOWN])
        
        return {
            "success": False,
            "error_type": error_type.value,
            "message": fallback,
            "is_retryable": is_retryable,
            "retry_strategy": self.RETRY_STRATEGIES.get(error_type),
            "technical_details": error_details if self.logger.level == logging.DEBUG else None
        }
    
    def get_retry_config(self, error_type: ErrorType) -> Optional[Dict[str, Any]]:
        """
        Get retry configuration for an error type.
        
        Args:
            error_type: Type of error
            
        Returns:
            Retry configuration or None if not retryable
        """
        return self.RETRY_STRATEGIES.get(error_type)
    
    def should_retry(self, error_type: ErrorType, retry_count: int = 0) -> bool:
        """
        Determine if an operation should be retried.
        
        Args:
            error_type: Type of error
            retry_count: Current retry count
            
        Returns:
            True if should retry
        """
        retry_config = self.RETRY_STRATEGIES.get(error_type)
        if not retry_config:
            return False
        
        return retry_count < retry_config.get("max_retries", 0)
    
    def get_error_log(self, filters: Optional[Dict[str, Any]] = None) -> list:
        """
        Get error log with optional filtering.
        
        Args:
            filters: Optional filters (error_type, user_id, namespace, etc.)
            
        Returns:
            List of error contexts
        """
        if not filters:
            return self.error_log
        
        filtered = self.error_log
        
        if "error_type" in filters:
            filtered = [e for e in filtered if e.error_type == filters["error_type"]]
        
        if "user_id" in filters:
            filtered = [e for e in filtered if e.user_id == filters["user_id"]]
        
        if "namespace" in filters:
            filtered = [e for e in filtered if e.namespace == filters["namespace"]]
        
        return filtered
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about errors.
        
        Returns:
            Error statistics
        """
        if not self.error_log:
            return {"total_errors": 0}
        
        error_types = {}
        for error in self.error_log:
            error_type = error.error_type.value
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        return {
            "total_errors": len(self.error_log),
            "error_types": error_types,
            "most_common": max(error_types.items(), key=lambda x: x[1])[0] if error_types else None
        }


class PineconeErrorHandler:
    """Specialized error handling for Pinecone operations."""
    
    @staticmethod
    def handle_search_error(error: Exception) -> Tuple[ErrorType, str]:
        """
        Identify and handle Pinecone search errors.
        
        Args:
            error: Exception from Pinecone search
            
        Returns:
            Tuple of (ErrorType, fallback_message)
        """
        error_str = str(error).lower()
        
        if "timeout" in error_str:
            return ErrorType.PINECONE_TIMEOUT, "Search timeout occurred"
        elif "connection" in error_str:
            return ErrorType.PINECONE_CONNECTION, "Connection to Pinecone failed"
        elif "index" in error_str:
            return ErrorType.PINECONE_INDEX_NOT_FOUND, "Index not found"
        elif "not found" in error_str:
            return ErrorType.PINECONE_RETRIEVAL, "No results found"
        else:
            return ErrorType.PINECONE_RETRIEVAL, "Pinecone retrieval failed"


class OpenAIErrorHandler:
    """Specialized error handling for OpenAI operations."""
    
    @staticmethod
    def handle_api_error(error: Exception) -> Tuple[ErrorType, str]:
        """
        Identify and handle OpenAI API errors.
        
        Args:
            error: Exception from OpenAI API
            
        Returns:
            Tuple of (ErrorType, fallback_message)
        """
        error_str = str(error).lower()
        
        if "timeout" in error_str or "timed out" in error_str:
            return ErrorType.OPENAI_TIMEOUT, "OpenAI request timed out"
        elif "rate" in error_str or "quota" in error_str:
            return ErrorType.OPENAI_RATE_LIMIT, "Rate limit exceeded"
        elif "invalid" in error_str and "key" in error_str:
            return ErrorType.OPENAI_INVALID_KEY, "Invalid API key"
        elif "unauthorized" in error_str or "401" in error_str:
            return ErrorType.UNAUTHORIZED, "Unauthorized access"
        else:
            return ErrorType.OPENAI_API, "OpenAI API error occurred"


if __name__ == "__main__":
    # Example usage
    handler = ErrorHandler()
    
    print("Testing Input Validation:")
    is_valid, error = handler.validate_input("Hello world")
    print(f"Valid: {is_valid}, Error: {error}")
    
    print("\nTesting Namespace Validation:")
    is_valid, error = handler.validate_namespace("studenthandbook", 
                                                  ["studenthandbook", "recipes", "onboarding"])
    print(f"Valid: {is_valid}, Error: {error}")
    
    print("\nError Statistics:")
    print(handler.get_error_statistics())
