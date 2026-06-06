# mcpserver/providers/types.py
from enum import Enum


class ProviderType(Enum):
    GOOGLE_CALENDAR = "google_calendar"
    OUTLOOK = "outlook"
    CALENDLY = "calendly"
