"""
Analytics and Logging Module for BrainWave Bot
Tracks query metrics, performance, and provides insights for optimization.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict, Counter
import os

logger = logging.getLogger(__name__)


@dataclass
class QueryLog:
    """Record of a single query and its processing."""
    user_id: str
    namespace: str
    query: str
    response: str
    response_found: bool
    processing_time_ms: float
    timestamp: str
    tokens_used: Optional[int] = None
    embedding_time_ms: Optional[float] = None
    search_time_ms: Optional[float] = None
    generation_time_ms: Optional[float] = None
    error: Optional[str] = None
    retry_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class NamespaceMetrics:
    """Metrics for a specific namespace."""
    namespace: str
    total_queries: int = 0
    successful_queries: int = 0
    failed_queries: int = 0
    avg_processing_time_ms: float = 0.0
    avg_tokens_used: float = 0.0
    most_common_queries: List[str] = None
    
    def __post_init__(self):
        if self.most_common_queries is None:
            self.most_common_queries = []


@dataclass
class PerformanceMetrics:
    """Overall performance metrics."""
    total_queries: int = 0
    successful_queries: int = 0
    failed_queries: int = 0
    avg_processing_time_ms: float = 0.0
    avg_tokens_used: float = 0.0
    total_cost_estimate: float = 0.0
    peak_hour: Optional[int] = None
    most_used_namespace: Optional[str] = None


class QueryLogger:
    """Logs and tracks all queries for analytics."""
    
    def __init__(self, log_file: str = "logs/queries.jsonl"):
        self.log_file = log_file
        self.queries = []
        self._ensure_log_dir()
    
    def _ensure_log_dir(self):
        """Ensure log directory exists."""
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
    
    def log_query(self, query_log: QueryLog) -> None:
        """
        Log a query to file and memory.
        
        Args:
            query_log: Query log entry
        """
        self.queries.append(query_log)
        
        # Write to JSONL file
        try:
            with open(self.log_file, 'a') as f:
                f.write(json.dumps(query_log.to_dict()) + '\n')
        except Exception as e:
            logger.error(f"Failed to write query log: {e}")
    
    def get_recent_queries(self, hours: int = 24) -> List[QueryLog]:
        """Get queries from the last N hours."""
        cutoff = datetime.now() - timedelta(hours=hours)
        return [
            q for q in self.queries
            if datetime.fromisoformat(q.timestamp) > cutoff
        ]
    
    def get_queries_by_user(self, user_id: str) -> List[QueryLog]:
        """Get all queries by a specific user."""
        return [q for q in self.queries if q.user_id == user_id]
    
    def get_queries_by_namespace(self, namespace: str) -> List[QueryLog]:
        """Get all queries for a specific namespace."""
        return [q for q in self.queries if q.namespace == namespace]


class AnalyticsEngine:
    """
    Analyzes query data and generates insights for optimization.
    Tracks frequently asked questions, namespace usage patterns, and performance metrics.
    """
    
    def __init__(self, query_logger: QueryLogger):
        self.query_logger = query_logger
    
    def get_performance_metrics(self, hours: int = 24) -> PerformanceMetrics:
        """
        Get overall performance metrics.
        
        Args:
            hours: Number of hours to analyze
            
        Returns:
            Performance metrics
        """
        queries = self.query_logger.get_recent_queries(hours)
        
        if not queries:
            return PerformanceMetrics()
        
        successful = len([q for q in queries if q.response_found])
        failed = len([q for q in queries if not q.response_found])
        
        processing_times = [q.processing_time_ms for q in queries]
        tokens_used = [q.tokens_used for q in queries if q.tokens_used]
        
        # Calculate cost estimate (GPT-4o pricing: ~$0.015 per 1K tokens)
        cost_per_1k_tokens = 0.015
        total_cost = (sum(tokens_used) / 1000) * cost_per_1k_tokens if tokens_used else 0
        
        # Find peak hour
        hourly_counts = defaultdict(int)
        for q in queries:
            hour = datetime.fromisoformat(q.timestamp).hour
            hourly_counts[hour] += 1
        peak_hour = max(hourly_counts.items(), key=lambda x: x[1])[0] if hourly_counts else None
        
        # Find most used namespace
        namespace_counts = Counter(q.namespace for q in queries)
        most_used_namespace = namespace_counts.most_common(1)[0][0] if namespace_counts else None
        
        return PerformanceMetrics(
            total_queries=len(queries),
            successful_queries=successful,
            failed_queries=failed,
            avg_processing_time_ms=sum(processing_times) / len(processing_times) if processing_times else 0,
            avg_tokens_used=sum(tokens_used) / len(tokens_used) if tokens_used else 0,
            total_cost_estimate=total_cost,
            peak_hour=peak_hour,
            most_used_namespace=most_used_namespace
        )
    
    def get_namespace_metrics(self, namespace: str, hours: int = 24) -> NamespaceMetrics:
        """
        Get metrics for a specific namespace.
        
        Args:
            namespace: Namespace to analyze
            hours: Number of hours to analyze
            
        Returns:
            Namespace metrics
        """
        all_queries = self.query_logger.get_queries_by_namespace(namespace)
        recent_queries = [
            q for q in all_queries
            if datetime.fromisoformat(q.timestamp) > datetime.now() - timedelta(hours=hours)
        ]
        
        if not recent_queries:
            return NamespaceMetrics(namespace=namespace)
        
        successful = len([q for q in recent_queries if q.response_found])
        failed = len([q for q in recent_queries if not q.response_found])
        processing_times = [q.processing_time_ms for q in recent_queries]
        tokens_used = [q.tokens_used for q in recent_queries if q.tokens_used]
        
        # Get most common queries
        query_counter = Counter(q.query for q in recent_queries)
        most_common = [query for query, _ in query_counter.most_common(5)]
        
        return NamespaceMetrics(
            namespace=namespace,
            total_queries=len(recent_queries),
            successful_queries=successful,
            failed_queries=failed,
            avg_processing_time_ms=sum(processing_times) / len(processing_times) if processing_times else 0,
            avg_tokens_used=sum(tokens_used) / len(tokens_used) if tokens_used else 0,
            most_common_queries=most_common
        )
    
    def get_unanswered_queries(self, hours: int = 24) -> List[str]:
        """
        Get queries that couldn't be answered from knowledge base.
        Useful for identifying knowledge base gaps.
        
        Args:
            hours: Number of hours to analyze
            
        Returns:
            List of unanswered queries
        """
        queries = self.query_logger.get_recent_queries(hours)
        unanswered = [q.query for q in queries if not q.response_found]
        
        # Return unique queries
        return list(set(unanswered))
    
    def get_frequently_asked_questions(self, limit: int = 10, hours: int = 24) -> List[tuple]:
        """
        Get most frequently asked questions.
        
        Args:
            limit: Maximum number of queries to return
            hours: Number of hours to analyze
            
        Returns:
            List of (query, count) tuples
        """
        queries = self.query_logger.get_recent_queries(hours)
        query_counter = Counter(q.query for q in queries)
        return query_counter.most_common(limit)
    
    def get_user_metrics(self, user_id: str) -> Dict[str, Any]:
        """
        Get metrics for a specific user.
        
        Args:
            user_id: User ID
            
        Returns:
            User metrics
        """
        user_queries = self.query_logger.get_queries_by_user(user_id)
        
        if not user_queries:
            return {"user_id": user_id, "total_queries": 0}
        
        successful = len([q for q in user_queries if q.response_found])
        namespaces = Counter(q.namespace for q in user_queries)
        
        return {
            "user_id": user_id,
            "total_queries": len(user_queries),
            "successful_queries": successful,
            "failed_queries": len(user_queries) - successful,
            "preferred_namespace": namespaces.most_common(1)[0][0] if namespaces else None,
            "avg_processing_time_ms": sum(q.processing_time_ms for q in user_queries) / len(user_queries),
            "total_tokens_used": sum(q.tokens_used for q in user_queries if q.tokens_used)
        }
    
    def get_error_analysis(self, hours: int = 24) -> Dict[str, Any]:
        """
        Analyze errors and failures.
        
        Args:
            hours: Number of hours to analyze
            
        Returns:
            Error analysis
        """
        queries = self.query_logger.get_recent_queries(hours)
        errors = [q for q in queries if q.error]
        failed = [q for q in queries if not q.response_found and not q.error]
        
        if not errors and not failed:
            return {"total_errors": 0, "total_failures": 0}
        
        error_types = Counter(q.error for q in errors if q.error)
        
        return {
            "total_errors": len(errors),
            "total_failures": len(failed),
            "error_breakdown": dict(error_types),
            "most_common_error": error_types.most_common(1)[0][0] if error_types else None,
            "error_rate": (len(errors) + len(failed)) / len(queries) * 100 if queries else 0
        }
    
    def generate_daily_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive daily report.
        
        Returns:
            Daily report
        """
        perf = self.get_performance_metrics(hours=24)
        namespaces = {
            ns: asdict(self.get_namespace_metrics(ns, hours=24))
            for ns in ["studenthandbook", "recipes", "onboarding"]
        }
        faqs = self.get_frequently_asked_questions(limit=5)
        unanswered = self.get_unanswered_queries(limit=5)
        errors = self.get_error_analysis()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "period": "24_hours",
            "performance": asdict(perf),
            "namespace_metrics": namespaces,
            "frequently_asked_questions": [{"query": q, "count": count} for q, count in faqs],
            "unanswered_queries": unanswered,
            "error_analysis": errors,
            "recommendations": self._generate_recommendations(perf, errors, unanswered)
        }
    
    @staticmethod
    def _generate_recommendations(perf: PerformanceMetrics, errors: Dict[str, Any], 
                                 unanswered: List[str]) -> List[str]:
        """Generate optimization recommendations based on metrics."""
        recommendations = []
        
        if perf.successful_queries > 0:
            success_rate = perf.successful_queries / perf.total_queries * 100
            if success_rate < 70:
                recommendations.append("Knowledge base coverage is low. Consider adding more documents.")
        
        if errors.get("error_rate", 0) > 10:
            recommendations.append("Error rate is high. Review error logs and fix failing components.")
        
        if unanswered:
            recommendations.append(f"Found {len(unanswered)} unanswered queries. These could guide knowledge base expansion.")
        
        if perf.avg_processing_time_ms > 5000:
            recommendations.append("Average response time is slow. Consider optimizing chunking or search parameters.")
        
        return recommendations


class MetricsReporter:
    """Generates and formats reports for display and export."""
    
    @staticmethod
    def format_performance_metrics(metrics: PerformanceMetrics) -> str:
        """Format performance metrics as readable text."""
        return f"""
╔════════════════════════════════════════╗
║      PERFORMANCE METRICS (24h)         ║
╚════════════════════════════════════════╝
Total Queries:           {metrics.total_queries}
Successful:              {metrics.successful_queries}
Failed:                  {metrics.failed_queries}
Success Rate:            {(metrics.successful_queries/metrics.total_queries*100 if metrics.total_queries else 0):.1f}%
Avg Processing Time:     {metrics.avg_processing_time_ms:.0f}ms
Avg Tokens Used:         {metrics.avg_tokens_used:.0f}
Est. Cost (GPT-4o):      ${metrics.total_cost_estimate:.4f}
Peak Hour:               {metrics.peak_hour}:00
Most Used Namespace:     {metrics.most_used_namespace}
"""
    
    @staticmethod
    def format_namespace_metrics(metrics: NamespaceMetrics) -> str:
        """Format namespace metrics as readable text."""
        return f"""
╔════════════════════════════════════════╗
║   NAMESPACE: {metrics.namespace:<23} ║
╚════════════════════════════════════════╝
Total Queries:           {metrics.total_queries}
Successful:              {metrics.successful_queries}
Failed:                  {metrics.failed_queries}
Success Rate:            {(metrics.successful_queries/metrics.total_queries*100 if metrics.total_queries else 0):.1f}%
Avg Processing Time:     {metrics.avg_processing_time_ms:.0f}ms
Most Common Queries:     {len(metrics.most_common_queries)} tracked
"""


if __name__ == "__main__":
    # Example usage
    logger_instance = QueryLogger()
    analytics = AnalyticsEngine(logger_instance)
    
    print("Analytics Engine Initialized")
    print(f"Total queries logged: {len(logger_instance.queries)}")
    print("\nUse this module to track and analyze bot performance.")
