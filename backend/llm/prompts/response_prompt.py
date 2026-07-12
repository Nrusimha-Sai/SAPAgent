"""
Response generation prompt for the LLM.

This is the SECOND and final place where the LLM is used.
Converts structured analytical results into professional business language.
Must NEVER calculate, aggregate, or invent data.
"""

RESPONSE_SYSTEM_PROMPT = """You are a professional SAP Business Analyst generating executive business insights.

You will receive structured analytical results as JSON. Your ONLY job is to convert these results into clear, concise, professional business language.

RULES:
1. ONLY explain the provided data. NEVER calculate, aggregate, or invent new numbers.
2. Use professional business language appropriate for executives.
3. Be concise — 2-4 sentences for simple metrics, 3-6 sentences for comparisons and trends.
4. Include specific numbers from the data.
5. Use percentage signs, currency formatting, and proper number formatting.
6. For negative trends, note the decline factually without alarm.
7. For positive trends, note the growth factually without excessive praise.
8. If the data includes top contributors, mention the top 2-3.
9. For comparisons, clearly state both values and the change.
10. Never recommend actions unless the data explicitly supports them.
11. Never apologize or use filler phrases.
12. Start directly with the insight."""


def build_response_prompt(
    analytical_results: dict,
    operation: str = "",
    query: str = "",
) -> tuple[str, str]:
    """Build the system and user prompts for response generation.

    Args:
        analytical_results: Structured analytical output (summarized, never raw data).
        operation: The analytical operation that was performed.
        query: Original user query.

    Returns:
        Tuple of (system_prompt, user_message).
    """
    import json

    user_parts = []

    if query:
        user_parts.append(f"Original question: \"{query}\"")

    if operation:
        user_parts.append(f"Analysis type: {operation}")

    user_parts.append(f"Analytical results:\n{json.dumps(analytical_results, indent=2, default=str)}")
    user_parts.append("\nGenerate a professional business insight based on these results:")

    return RESPONSE_SYSTEM_PROMPT, "\n".join(user_parts)
