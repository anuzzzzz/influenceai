"""
Conversation state machine — enforces valid transitions.
All status changes MUST go through transition_conversation().
"""
from datetime import datetime
from typing import Optional, Any
from app.dependencies import get_supabase_client


class InvalidTransitionError(Exception):
    pass


class InvariantViolationError(Exception):
    pass


class ConcurrencyConflictError(Exception):
    pass


# Valid state transitions
ALLOWED_TRANSITIONS = {
    "queued":          {"follow_sent", "dm_sent", "email_sent", "paused"},
    "follow_sent":     {"follow_accepted", "dm_sent", "paused"},
    "follow_accepted": {"dm_sent", "paused"},
    "email_sent":      {"replied", "follow_up_1", "ghosted", "paused"},
    "dm_sent":         {"replied", "follow_up_1", "ghosted", "paused"},
    "follow_up_1":     {"replied", "follow_up_2", "ghosted", "paused"},
    "follow_up_2":     {"replied", "ghosted", "paused"},
    "replied":         {"negotiating", "paused"},
    "negotiating":     {"confirmed", "rejected", "escalated", "paused"},
    "escalated":       {"confirmed", "rejected", "paused"},
    "paused":          {"queued", "dm_sent", "negotiating"},
}

# All valid statuses
ALL_STATUSES = set(ALLOWED_TRANSITIONS.keys()) | {
    "confirmed", "rejected", "ghosted"  # terminal states
}

# Kanban column ordering for display
KANBAN_ORDER = [
    "queued", "follow_sent", "follow_accepted",
    "dm_sent", "email_sent",
    "follow_up_1", "follow_up_2",
    "replied", "negotiating",
    "escalated", "confirmed", "rejected", "ghosted", "paused"
]


def validate_transition(current_status: str, new_status: str) -> bool:
    """Check if a status transition is valid."""
    if current_status not in ALLOWED_TRANSITIONS:
        return False  # terminal state, no transitions allowed
    return new_status in ALLOWED_TRANSITIONS[current_status]


async def transition_conversation(
    conversation_id: str,
    new_status: str,
    **updates: Any
) -> dict:
    """
    Atomically transition conversation status with optimistic locking.
    
    Args:
        conversation_id: UUID of the conversation
        new_status: Target status
        **updates: Additional fields to update (e.g., agreed_amount=5000)
    
    Returns:
        Updated conversation dict
    
    Raises:
        InvalidTransitionError: If transition is not allowed
        ConcurrencyConflictError: If another process modified the conversation
    """
    supabase = get_supabase_client()
    
    # 1. Fetch current conversation
    result = supabase.table("conversations") \
        .select("*") \
        .eq("id", conversation_id) \
        .execute()
    
    if not result.data:
        raise ValueError(f"Conversation {conversation_id} not found")
    
    conv = result.data[0]
    current_status = conv["status"]
    current_version = conv["version"]
    
    # 2. Validate transition
    if not validate_transition(current_status, new_status):
        raise InvalidTransitionError(
            f"Cannot transition from '{current_status}' to '{new_status}'. "
            f"Allowed: {ALLOWED_TRANSITIONS.get(current_status, set())}"
        )
    
    # 3. Build update payload
    update_data = {
        "status": new_status,
        "version": current_version + 1,
        "updated_at": datetime.utcnow().isoformat(),
    }
    
    # Add any extra fields
    for key, value in updates.items():
        if value is not None:
            if isinstance(value, datetime):
                update_data[key] = value.isoformat()
            else:
                update_data[key] = value
    
    # 4. Optimistic lock — only update if version matches
    result = supabase.table("conversations") \
        .update(update_data) \
        .eq("id", conversation_id) \
        .eq("version", current_version) \
        .execute()
    
    if not result.data:
        raise ConcurrencyConflictError(
            f"Conversation {conversation_id} was modified by another process. "
            f"Expected version {current_version}. Retry."
        )
    
    # 5. Log the transition
    supabase.table("audit_log").insert({
        "actor_type": "system",
        "action": "status_transition",
        "resource_type": "conversation",
        "resource_id": conversation_id,
        "details": {
            "from": current_status,
            "to": new_status,
            "extra_updates": list(updates.keys())
        }
    }).execute()
    
    return result.data[0]
