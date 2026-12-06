from pydantic import BaseModel


class SystemMetricsResponse(BaseModel):
    """Response schema containing current server process metrics."""

    cpu_percent: float
    memory_percent: float
    memory_used_mb: int