# Implementation Tasks

## Phase 1 — Project Foundation & Core Infrastructure
- `[x]` requirements.txt
- `[x]` config/settings.py
- `[x]` config/constants.py
- `[x]` config/logging.py
- `[x]` utils/exceptions.py
- `[x]` utils/datetime.py
- `[x]` utils/formatting.py
- `[x]` utils/validators.py
- `[x]` api/models/requests.py
- `[x]` api/models/responses.py
- `[x]` api/exception_handlers/handlers.py
- `[x]` api/dependencies/deps.py
- `[x]` api/routes/analyze.py
- `[x]` api/routes/metadata.py
- `[x]` main.py
- `[x]` Phase 1 verification

## Phase 2 — Metadata Intelligence Layer
- `[x]` metadata/models.py
- `[x]` metadata/parser.py
- `[x]` metadata/field_classifier.py
- `[x]` metadata/registry.py
- `[x]` metadata/relationship_registry.py
- `[x]` metadata/capability_registry.py
- `[x]` data/sample_metadata/ (Sales + Purchase XML)
- `[x]` Phase 2 verification

## Phase 3 — SAP Integration Layer
- `[x]` sap/models.py
- `[x]` sap/authentication.py
- `[x]` sap/query_builder.py
- `[x]` sap/pagination.py
- `[x]` sap/normalizer.py
- `[x]` sap/client.py
- `[x]` Phase 3 verification

## Phase 4 — Planning Engine
- `[x]` planner/models.py
- `[x]` llm/client.py
- `[x]` llm/prompts/intent_prompt.py
- `[x]` llm/prompts/response_prompt.py
- `[x]` llm/intent.py
- `[x]` llm/insights.py
- `[x]` planner/query_planner.py
- `[x]` planner/execution_planner.py
- `[x]` planner/optimizer.py
- `[x]` Phase 4 verification

## Phase 5 — Analytics Engine & Tools
- `[x]` tools/base_tool.py
- `[x]` tools/sales_tool.py
- `[x]` tools/purchase_tool.py
- `[x]` tools/tool_registry.py
- `[x]` analytics/aggregation.py
- `[x]` analytics/filtering.py
- `[x]` analytics/grouping.py
- `[x]` analytics/ranking.py
- `[x]` analytics/comparison.py
- `[x]` analytics/trends.py
- `[x]` analytics/contribution.py
- `[x]` analytics/kpi.py
- `[x]` analytics/root_cause.py
- `[x]` analytics/explainability.py
- `[x]` analytics/forecasting.py
- `[x]` Phase 5 verification

## Phase 6 — Orchestration & Integration
- `[x]` agents/context.py
- `[x]` agents/orchestrator.py
- `[x]` End-to-end integration
- `[x]` Phase 6 verification

## Phase 7 — Sandbox Integration
- `[x]` Update Configuration to support Multiple Base URLs
- `[x]` Update SAPClient & QueryBuilder to use Domain URLs
- `[x]` Update Domain Tools to inject respective URL
- `[x]` Load real SAP Sales Order XML Metadata
- `[x]` Load real SAP Purchase Order XML Metadata
