# Error Handling & Logging Implementation Guide

## Overview

This guide documents the enhanced error handling and logging/optimization features implemented in BrainWave Bot. These improvements ensure robust error recovery, comprehensive monitoring, and data-driven optimization.

---

## 🛡️ Error Handling System

### Components

#### 1. **error_handler.py** - Core Error Management
Located: `src/utils/error_handler.py`

**Provides:**
- Centralized error classification and handling
- Fallback responses for user-facing errors
- Retry logic with exponential backoff
- Error logging and statistics

**Error Types:**
```
Input Errors:
- INVALID_INPUT
- EMPTY_INPUT
- UNSUPPORTED_FORMAT

Pinecone Errors:
- PINECONE_CONNECTION
- PINECONE_RETRIEVAL
- PINECONE_TIMEOUT
- PINECONE_INDEX_NOT_FOUND

OpenAI Errors:
- OPENAI_API
- OPENAI_TIMEOUT
- OPENAI_RATE_LIMIT
- OPENAI_INVALID_KEY

Embedding Errors:
- EMBEDDING_FAILED
- EMBEDDING_TIMEOUT

General Errors:
- UNAUTHORIZED
- SERVICE_UNAVAILABLE
- UNKNOWN
```

### Usage Examples

#### Input Validation
```python
from src.utils.error_handler import ErrorHandler

handler = ErrorHandler()

# Validate user input
is_valid, error = handler.validate_input("What is the attendance policy?")
if not is_valid:
    fallback = handler.FALLBACK_RESPONSES[error]
    send_to_user(fallback)

# Validate namespace
is_valid, error = handler.validate_namespace("studenthandbook", ["studenthandbook", "recipes"])
```

#### Error Handling with Recovery
```python
from src.utils.error_handler import ErrorHandler, ErrorContext, ErrorType

handler = ErrorHandler()

try:
    # Pinecone search
    results = pinecone_client.search(query)
except Exception as e:
    # Handle error with retry logic
    error_context = ErrorContext(
        error_type=ErrorType.PINECONE_RETRIEVAL,
        message=str(e),
        user_id="user_123",
        namespace="studenthandbook"
    )
    
    error_response = handler.handle_error(e, ErrorType.PINECONE_RETRIEVAL, error_context)
    
    if error_response["is_retryable"]:
        retry_config = error_response["retry_strategy"]
        # Implement retry with backoff
        for attempt in range(retry_config["max_retries"]):
            wait_time = retry_config["backoff"] ** attempt
            time.sleep(wait_time)
            # Retry operation
```

#### Getting Error Statistics
```python
# View all errors
errors = handler.get_error_log()

# Filter errors by type
pinecone_errors = handler.get_error_log({"error_type": ErrorType.PINECONE_TIMEOUT})

# Get statistics
stats = handler.get_error_statistics()
print(f"Total errors: {stats['total_errors']}")
print(f"Most common: {stats['most_common']}")
```

---

## 📊 Logging & Analytics System

### Components

#### 1. **analytics.py** - Query Tracking & Performance Metrics
Located: `src/utils/analytics.py`

**Provides:**
- Query logging to JSONL files
- Performance metrics calculation
- Namespace usage analysis
- User behavior tracking
- Unanswered query identification
- FAQ extraction
- Daily report generation

### QueryLog Entry Structure
```python
@dataclass
class QueryLog:
    user_id: str                      # Telegram user ID
    namespace: str                    # Knowledge base used
    query: str                        # User's question
    response: str                     # Bot's answer
    response_found: bool              # Was answer found in KB?
    processing_time_ms: float         # Total processing time
    timestamp: str                    # ISO timestamp
    tokens_used: Optional[int]        # Tokens consumed
    embedding_time_ms: Optional[float]  # Embedding generation time
    search_time_ms: Optional[float]     # Vector search time
    generation_time_ms: Optional[float] # LLM response time
    error: Optional[str]              # Error message if failed
    retry_count: int                  # Retry attempts made
```

### Usage Examples

#### Logging a Query
```python
from src.utils.analytics import QueryLogger, QueryLog
import time

logger = QueryLogger(log_file="logs/queries.jsonl")

# Track processing
start_time = time.time()

try:
    # Process query...
    response = bot.process_query("What is attendance policy?")
    
    processing_time = (time.time() - start_time) * 1000
    
    log_entry = QueryLog(
        user_id="123456789",
        namespace="studenthandbook",
        query="What is attendance policy?",
        response="Students must maintain 75% attendance...",
        response_found=True,
        processing_time_ms=processing_time,
        tokens_used=150,
        embedding_time_ms=50,
        search_time_ms=100,
        generation_time_ms=250
    )
    
    logger.log_query(log_entry)
except Exception as e:
    # Log failed query
    log_entry = QueryLog(
        user_id="123456789",
        namespace="studenthandbook",
        query="What is attendance policy?",
        response="",
        response_found=False,
        processing_time_ms=(time.time() - start_time) * 1000,
        error=str(e)
    )
    logger.log_query(log_entry)
```

#### Analyzing Performance
```python
from src.utils.analytics import QueryLogger, AnalyticsEngine

logger = QueryLogger()
analytics = AnalyticsEngine(logger)

# Get 24-hour performance metrics
metrics = analytics.get_performance_metrics(hours=24)
print(f"Success rate: {metrics.successful_queries / metrics.total_queries * 100:.1f}%")
print(f"Avg processing time: {metrics.avg_processing_time_ms:.0f}ms")
print(f"Est. cost: ${metrics.total_cost_estimate:.4f}")

# Analyze namespace usage
ns_metrics = analytics.get_namespace_metrics("studenthandbook", hours=24)
print(f"Studenthandbook queries: {ns_metrics.total_queries}")
print(f"Most common: {ns_metrics.most_common_queries[0]}")

# Find unanswered queries
unanswered = analytics.get_unanswered_queries(hours=24)
print(f"Unanswered questions: {unanswered}")

# Get frequently asked questions
faqs = analytics.get_frequently_asked_questions(limit=10)
for query, count in faqs:
    print(f"Q: {query} (asked {count} times)")
```

#### Generating Reports
```python
# Daily report
daily_report = analytics.generate_daily_report()

print(f"Total queries (24h): {daily_report['performance']['total_queries']}")
print(f"Success rate: {daily_report['performance']['successful_queries'] / daily_report['performance']['total_queries'] * 100:.1f}%")

print("\nFrequently Asked Questions:")
for qa in daily_report['frequently_asked_questions']:
    print(f"- {qa['query']} ({qa['count']} times)")

print("\nRecommendations:")
for rec in daily_report['recommendations']:
    print(f"- {rec}")
```

#### User Analytics
```python
# Get specific user metrics
user_metrics = analytics.get_user_metrics("123456789")
print(f"User queries: {user_metrics['total_queries']}")
print(f"Preferred namespace: {user_metrics['preferred_namespace']}")
print(f"Success rate: {user_metrics['successful_queries'] / user_metrics['total_queries'] * 100:.1f}%")
```

#### Error Analysis
```python
# Analyze errors
errors = analytics.get_error_analysis(hours=24)
print(f"Error rate: {errors['error_rate']:.1f}%")
print(f"Most common error: {errors['most_common_error']}")
print(f"Error breakdown: {errors['error_breakdown']}")
```

---

## 🔄 Integration with n8n Workflow

### Error Handling Nodes in n8n

#### 1. **Input Validation Node**
```
Function Node: Validate Input
├─ Check if message is empty
├─ Validate message length (1-2000 chars)
├─ Check for unsupported formats
└─ Route to appropriate handler
```

**Implementation:**
```javascript
// n8n Function Node
const input = $json.message.text || "";
const isValid = input.trim().length > 0 && input.length < 2000;

if (!isValid) {
    return {
        valid: false,
        error_type: "INVALID_INPUT",
        fallback: "Please send a clear question..."
    };
}

return {
    valid: true,
    input: input.trim()
};
```

#### 2. **Pinecone Error Handler Node**
```
Try-Catch Pattern:
├─ Try: Execute Pinecone search
├─ Catch: Handle specific errors
│   ├─ Timeout → Retry with backoff
│   ├─ Connection Error → Use fallback
│   └─ Not Found → Return empty results
└─ Finally: Log attempt
```

**Implementation:**
```javascript
// n8n Function Node - Pinecone Wrapper
try {
    const results = await pinecone.search({
        query: $json.query,
        namespace: $json.namespace,
        topK: 5
    });
    
    return {
        success: true,
        results: results,
        time_ms: Date.now() - startTime
    };
} catch (error) {
    if (error.code === "TIMEOUT") {
        return {
            success: false,
            error_type: "PINECONE_TIMEOUT",
            retryable: true,
            fallback: "Search is taking longer than expected..."
        };
    }
    // Handle other error types
}
```

#### 3. **OpenAI Error Handler Node**
```
Retry Logic:
├─ Attempt 1: OpenAI API call
├─ On Failure:
│   ├─ Check error type
│   ├─ If rate limit: Wait with exponential backoff
│   ├─ If timeout: Retry with shorter context
│   └─ Otherwise: Use fallback
└─ Max retries: 3
```

#### 4. **Fallback Response Node**
```
Determine Fallback:
├─ User-friendly error message (from error_handler.py)
├─ Suggested action (retry, contact support, etc.)
└─ Log error for analysis
```

---

## 📈 Dashboard & Monitoring

### Metrics to Track

**Real-time Metrics:**
- Current query processing time
- API rate limits remaining
- Pinecone index health
- Response accuracy rate

**24-hour Metrics:**
- Total queries processed
- Success rate
- Average response time
- Cost estimate
- Error rate

**Knowledge Base Metrics:**
- Most used namespace
- Peak usage hours
- Document coverage gaps
- Unanswered questions

### Log Files

**Location:** `logs/`

```
logs/
├── queries.jsonl          # All query records (1 JSON per line)
├── errors.log             # Error log stream
├── daily_reports/         # Daily analytics reports
│   ├── 2025-11-16.json
│   └── 2025-11-17.json
└── performance.log        # Performance metrics
```

### Accessing Logs

```python
# Read query log
import json

with open("logs/queries.jsonl", "r") as f:
    for line in f:
        query_data = json.loads(line)
        print(query_data)

# Analyze with pandas
import pandas as pd

queries = []
with open("logs/queries.jsonl", "r") as f:
    for line in f:
        queries.append(json.loads(line))

df = pd.DataFrame(queries)
print(df.groupby("namespace").size())
print(df["processing_time_ms"].describe())
```

---

## 🔧 Configuration

### config.json Updates

```json
{
  "error_handling": {
    "max_retries": 3,
    "backoff_strategy": "exponential",
    "log_errors": true,
    "fallback_enabled": true
  },
  "logging": {
    "enabled": true,
    "log_file": "logs/queries.jsonl",
    "level": "INFO",
    "track_performance": true
  },
  "analytics": {
    "enabled": true,
    "track_unanswered": true,
    "generate_daily_reports": true,
    "report_time": "00:00",
    "metrics_enabled": [
      "query_count",
      "success_rate",
      "processing_time",
      "token_usage",
      "error_rate"
    ]
  }
}
```

---

## 🚀 Implementation Checklist

- [x] Error handling module created (`error_handler.py`)
- [x] Analytics/logging module created (`analytics.py`)
- [x] Upload script updated with retry logic
- [x] Input validation implemented
- [x] Fallback responses configured
- [ ] n8n workflow nodes updated with error handlers
- [ ] Logging endpoints integrated
- [ ] Dashboard created
- [ ] Daily reports configured
- [ ] Monitoring alerts set up
- [ ] Documentation completed

---

## 🎯 Best Practices

### Error Handling
1. **Always validate input** before processing
2. **Use specific error types** for targeted handling
3. **Implement retry logic** for transient failures
4. **Log detailed context** for debugging
5. **Provide user-friendly fallbacks** for all errors

### Logging
1. **Log all queries** (successful and failed)
2. **Track processing times** for performance monitoring
3. **Monitor error patterns** to identify systemic issues
4. **Generate daily reports** for insights
5. **Use logs to guide KB improvements**

### Optimization
1. **Review unanswered queries** to expand KB
2. **Analyze popular questions** to improve responses
3. **Monitor response times** to optimize chunking
4. **Track user patterns** for better UX
5. **Review errors** to prevent recurrence

---

## 📞 Troubleshooting

### Common Issues

**Issue:** High error rate for Pinecone
**Solution:** Check namespace configuration, verify vectors are uploaded

**Issue:** Long processing times
**Solution:** Reduce chunk size, optimize query preprocessing

**Issue:** High API costs
**Solution:** Review token usage, consider using cheaper models

**Issue:** Missing logs
**Solution:** Check file permissions, verify log directory exists

---

## 📚 Additional Resources

- [Error Handler Module](../utils/error_handler.py)
- [Analytics Module](../utils/analytics.py)
- [Upload Script](./upload.py)
- [Configuration](../../config.json)
