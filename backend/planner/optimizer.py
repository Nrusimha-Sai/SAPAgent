"""
Execution optimizer — validates and optimizes execution plans.
"""

from __future__ import annotations

from config.constants import DEFAULT_TOP_LIMIT, MAX_TOP_LIMIT
from config.logging import get_logger
from planner.models import ExecutionPlan

logger = get_logger(__name__)


class ExecutionOptimizer:
    """Validates and optimizes execution plans before execution.

    Rules:
    - Only request required fields ($select)
    - Always filter in SAP ($filter) when possible
    - Sort in SAP ($orderby) when feasible
    - Limit records ($top)
    - Minimize network traffic
    """

    def optimize(self, plan: ExecutionPlan) -> ExecutionPlan:
        """Optimize an execution plan.

        Args:
            plan: The execution plan to optimize.

        Returns:
            Optimized execution plan.
        """
        for step in plan.steps:
            # Ensure $top is set
            if step.top is None or step.top > MAX_TOP_LIMIT:
                step.top = DEFAULT_TOP_LIMIT

            # Remove duplicate select fields
            step.select_fields = list(dict.fromkeys(step.select_fields))

            # Remove duplicate filters
            step.filter_expressions = list(
                dict.fromkeys(step.filter_expressions)
            )

        logger.debug("Execution plan optimized", steps=len(plan.steps))
        return plan
