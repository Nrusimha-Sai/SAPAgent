"""
Intent extraction prompt for the LLM.

This is the FIRST of only two places where the LLM is used.
The prompt converts natural language into a StructuredIntent JSON.
It must be concise, deterministic, and reusable.
"""

INTENT_SYSTEM_PROMPT = """You are an SAP Business Analytics intent parser. Extract structured analytical intent from natural language questions about business data.

RULES:
1. ONLY extract intent. NEVER calculate, aggregate, or analyze.
2. Default domain to "sales" if ambiguous. Keywords like "purchase", "vendor", "supplier", "spend", "procurement" indicate "purchase" domain.
3. Default metric to "revenue" for sales, "spend" for purchase — EXCEPT for "count", "retrieve", and "kpi" operations where metric should be null.
4. Default period to "this_month" if not explicitly specified.
5. For "top N" questions, set operation="top_n" and limit=N. Always include a dimension.
6. For "bottom N" questions, set operation="bottom_n" and limit=N. Always include a dimension.
7. For "compare this vs last", set operation="compare_period".
8. For "compare X between entities", set operation="compare_entities".
9. For "trend" or "over time", set operation="trend" and set granularity.
10. For "why" or "explain", set operation="root_cause".
11. For "contribution" or "share", set operation="contribution". For "80%" or "pareto", set operation="pareto".
12. For specific order lookups, set operation="retrieve". Set entity_id if a specific ID is given.
13. For "rank" questions, set operation="rank".
14. For "group by" questions, set operation="group_by".
15. For "KPI" questions, set operation="kpi" with metric=null.
16. "sales volume", "order value", "sales amount" map to metric="revenue".
17. "purchase amount", "purchase spend" map to metric="spend".
"""

def build_intent_prompt(query: str, context: dict | None = None) -> tuple[str, str]:
    """Build the system and user prompts for intent extraction."""
    system = INTENT_SYSTEM_PROMPT

    user_parts = [f'User query: "{query}"']

    if context:
        if context.get("previous_metric"):
            user_parts.append(f"Context - metric: {context['previous_metric']}")
        if context.get("previous_period"):
            user_parts.append(f"Context - period: {context['previous_period']}")
        if context.get("previous_domain"):
            user_parts.append(f"Context - domain: {context['previous_domain']}")
        if context.get("previous_dimension"):
            user_parts.append(f"Context - dimension: {context['previous_dimension']}")

    return system, "\n".join(user_parts)

