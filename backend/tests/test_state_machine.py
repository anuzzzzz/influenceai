"""Tests for conversation state machine."""
import pytest
from app.core.state_machine import (
    validate_transition,
    ALLOWED_TRANSITIONS,
    ALL_STATUSES,
    KANBAN_ORDER,
    InvalidTransitionError,
)


class TestStateTransitions:
    """Test all valid and invalid state transitions."""
    
    def test_queued_to_dm_sent(self):
        assert validate_transition("queued", "dm_sent") is True
    
    def test_queued_to_email_sent(self):
        assert validate_transition("queued", "email_sent") is True
    
    def test_queued_to_follow_sent(self):
        assert validate_transition("queued", "follow_sent") is True
    
    def test_queued_to_paused(self):
        assert validate_transition("queued", "paused") is True
    
    def test_queued_to_confirmed_invalid(self):
        """Can't jump from queued directly to confirmed."""
        assert validate_transition("queued", "confirmed") is False
    
    def test_queued_to_negotiating_invalid(self):
        assert validate_transition("queued", "negotiating") is False
    
    def test_dm_sent_to_replied(self):
        assert validate_transition("dm_sent", "replied") is True
    
    def test_dm_sent_to_follow_up_1(self):
        assert validate_transition("dm_sent", "follow_up_1") is True
    
    def test_dm_sent_to_ghosted(self):
        assert validate_transition("dm_sent", "ghosted") is True
    
    def test_replied_to_negotiating(self):
        assert validate_transition("replied", "negotiating") is True
    
    def test_negotiating_to_confirmed(self):
        assert validate_transition("negotiating", "confirmed") is True
    
    def test_negotiating_to_rejected(self):
        assert validate_transition("negotiating", "rejected") is True
    
    def test_negotiating_to_escalated(self):
        assert validate_transition("negotiating", "escalated") is True
    
    def test_escalated_to_confirmed(self):
        assert validate_transition("escalated", "confirmed") is True
    
    def test_escalated_to_rejected(self):
        assert validate_transition("escalated", "rejected") is True
    
    def test_confirmed_is_terminal(self):
        """Confirmed is a terminal state — no transitions out."""
        assert validate_transition("confirmed", "negotiating") is False
        assert validate_transition("confirmed", "queued") is False
    
    def test_rejected_is_terminal(self):
        assert validate_transition("rejected", "queued") is False
    
    def test_ghosted_is_terminal(self):
        assert validate_transition("ghosted", "queued") is False
    
    def test_paused_can_resume(self):
        assert validate_transition("paused", "queued") is True
        assert validate_transition("paused", "dm_sent") is True
        assert validate_transition("paused", "negotiating") is True
    
    def test_follow_sent_to_follow_accepted(self):
        assert validate_transition("follow_sent", "follow_accepted") is True
    
    def test_follow_sent_to_dm_sent_fallback(self):
        """After follow timeout, fallback to DM from brand account."""
        assert validate_transition("follow_sent", "dm_sent") is True
    
    def test_follow_accepted_to_dm_sent(self):
        assert validate_transition("follow_accepted", "dm_sent") is True
    
    def test_follow_up_chain(self):
        assert validate_transition("follow_up_1", "replied") is True
        assert validate_transition("follow_up_1", "follow_up_2") is True
        assert validate_transition("follow_up_1", "ghosted") is True
        assert validate_transition("follow_up_2", "replied") is True
        assert validate_transition("follow_up_2", "ghosted") is True
    
    def test_follow_up_2_cannot_follow_up_3(self):
        """Max 2 follow-ups."""
        assert "follow_up_3" not in ALLOWED_TRANSITIONS.get("follow_up_2", set())


class TestStateMachineCompleteness:
    """Verify the state machine covers all expected statuses."""
    
    def test_all_statuses_are_known(self):
        """Every status in ALLOWED_TRANSITIONS keys + terminal states is in ALL_STATUSES."""
        for status in ALLOWED_TRANSITIONS:
            assert status in ALL_STATUSES
        for targets in ALLOWED_TRANSITIONS.values():
            for target in targets:
                assert target in ALL_STATUSES
    
    def test_kanban_covers_all_statuses(self):
        """Kanban order includes all statuses for display."""
        for status in ALL_STATUSES:
            assert status in KANBAN_ORDER, f"{status} missing from KANBAN_ORDER"
    
    def test_no_self_transitions(self):
        """A status should not transition to itself."""
        for status, targets in ALLOWED_TRANSITIONS.items():
            assert status not in targets, f"{status} allows self-transition"
    
    def test_every_non_terminal_status_can_pause(self):
        """Every non-terminal, non-paused status should be able to pause."""
        terminal = {"confirmed", "rejected", "ghosted"}
        for status in ALLOWED_TRANSITIONS:
            if status not in terminal and status != "paused":
                assert "paused" in ALLOWED_TRANSITIONS[status], \
                    f"{status} cannot transition to paused"


class TestHappyPaths:
    """Test complete conversation flows."""
    
    def test_basic_dm_flow(self):
        """queued → dm_sent → replied → negotiating → confirmed"""
        flow = ["queued", "dm_sent", "replied", "negotiating", "confirmed"]
        for i in range(len(flow) - 1):
            assert validate_transition(flow[i], flow[i + 1]), \
                f"Failed: {flow[i]} → {flow[i + 1]}"
    
    def test_follow_then_dm_flow(self):
        """queued → follow_sent → follow_accepted → dm_sent → replied → negotiating → confirmed"""
        flow = ["queued", "follow_sent", "follow_accepted", "dm_sent",
                "replied", "negotiating", "confirmed"]
        for i in range(len(flow) - 1):
            assert validate_transition(flow[i], flow[i + 1])
    
    def test_escalation_flow(self):
        """queued → dm_sent → replied → negotiating → escalated → confirmed"""
        flow = ["queued", "dm_sent", "replied", "negotiating", "escalated", "confirmed"]
        for i in range(len(flow) - 1):
            assert validate_transition(flow[i], flow[i + 1])
    
    def test_ghost_after_followups(self):
        """queued → dm_sent → follow_up_1 → follow_up_2 → ghosted"""
        flow = ["queued", "dm_sent", "follow_up_1", "follow_up_2", "ghosted"]
        for i in range(len(flow) - 1):
            assert validate_transition(flow[i], flow[i + 1])
    
    def test_email_flow(self):
        """queued → email_sent → replied → negotiating → confirmed"""
        flow = ["queued", "email_sent", "replied", "negotiating", "confirmed"]
        for i in range(len(flow) - 1):
            assert validate_transition(flow[i], flow[i + 1])
    
    def test_pause_and_resume(self):
        """queued → dm_sent → paused → dm_sent → replied"""
        assert validate_transition("queued", "dm_sent")
        assert validate_transition("dm_sent", "paused")
        assert validate_transition("paused", "dm_sent")
    
    def test_follow_timeout_fallback(self):
        """Follow not accepted → fallback to brand DM."""
        assert validate_transition("queued", "follow_sent")
        assert validate_transition("follow_sent", "dm_sent")  # fallback
