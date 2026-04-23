"""API v1 router aggregation."""

from app.core.router import RouteRegistry
from app.api.v1 import (
    auth, sessions, tickets, ai, templates, customers,
    dashboard, compliance, channels, prompts, sentiment,
    api_keys, webhooks, marketing, translation,
    sessions_extended, channels_webhook, templates_culture,
    ticket_templates, marketing_rules, files, sdks, intent_config,
    system, sandbox, knowledge, notifications, customer_profiles, model_router,
    chat,
)

api_router = (
    RouteRegistry()
    .add(auth.router, prefix="/auth", tags=["Authentication"])
    .add(sessions.router, prefix="/sessions", tags=["Sessions"])
    .add(sessions_extended.router, prefix="/sessions", tags=["Session Extended"])
    .add(tickets.router, prefix="/tickets", tags=["Tickets"])
    .add(ticket_templates.router, prefix="/ticket-templates", tags=["Ticket Templates"])
    .add(ai.router, prefix="/ai", tags=["AI Capabilities"])
    .add(intent_config.router, prefix="/ai/intent", tags=["Intent Config"])
    .add(prompts.router, prefix="/ai/prompts", tags=["Prompt Templates"])
    .add(sentiment.router, prefix="/sentiment", tags=["Sentiment Analysis"])
    .add(templates.router, prefix="/templates", tags=["Templates"])
    .add(templates_culture.router, prefix="/templates", tags=["Template Culture"])
    .add(customers.router, prefix="/customers", tags=["Customers"])
    .add(customer_profiles.router, prefix="/customer-profiles", tags=["Customer Profiles"])
    .add(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
    .add(compliance.router, prefix="/compliance", tags=["Compliance"])
    .add(channels.router, prefix="/channels", tags=["Channels"])
    .add(channels_webhook.router, prefix="/channels", tags=["Channel Webhooks"])
    .add(api_keys.router, prefix="/api-keys", tags=["Open API"])
    .add(webhooks.router, prefix="/webhooks", tags=["Webhooks"])
    .add(marketing.router, prefix="/marketing", tags=["Marketing"])
    .add(marketing_rules.router, prefix="/marketing", tags=["Marketing Rules"])
    .add(translation.router, prefix="/translation", tags=["Translation"])
    .add(files.router, prefix="", tags=["Files"])
    .add(sdks.router, prefix="/sdks", tags=["SDKs"])
    .add(system.router, prefix="/system", tags=["System"])
    .add(sandbox.router, prefix="/api", tags=["API Sandbox"])
    .add(knowledge.router, prefix="/knowledge", tags=["Knowledge Base"])
    .add(notifications.router, prefix="/notifications", tags=["Notifications"])
    .add(model_router.router, prefix="/model-router", tags=["AI Model Router"])
    .add(chat.router, prefix="/chat", tags=["AI Chat"])
    .build()
)
