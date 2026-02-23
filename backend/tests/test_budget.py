"""Tests for budget reservation and concurrency protection.

These are unit tests for the budget logic. Integration tests with
real Supabase + SELECT FOR UPDATE are in test_integration.py.
"""
import pytest


def reserve_budget_pure(budget_total, reserved, committed, amount):
    """Pure function version of budget reservation logic for testing."""
    if budget_total is None:
        return True, reserved, committed  # no cap
    
    available = budget_total - reserved - committed
    if amount > available:
        return False, reserved, committed  # over budget
    
    return True, reserved + amount, committed


def commit_budget_pure(reserved, committed, amount):
    """Move from reserved → committed."""
    return reserved - amount, committed + amount


def release_budget_pure(reserved, amount):
    """Release reserved budget."""
    return max(reserved - amount, 0)


class TestBudgetReservation:
    def test_reserve_within_budget(self):
        ok, reserved, committed = reserve_budget_pure(
            budget_total=100000, reserved=0, committed=0, amount=10000
        )
        assert ok is True
        assert reserved == 10000
        assert committed == 0
    
    def test_reserve_exceeds_budget(self):
        ok, reserved, committed = reserve_budget_pure(
            budget_total=100000, reserved=90000, committed=0, amount=20000
        )
        assert ok is False
        assert reserved == 90000  # unchanged
    
    def test_reserve_with_existing_committed(self):
        ok, reserved, committed = reserve_budget_pure(
            budget_total=100000, reserved=20000, committed=60000, amount=20000
        )
        assert ok is True
        assert reserved == 40000
    
    def test_reserve_exact_remaining(self):
        ok, reserved, committed = reserve_budget_pure(
            budget_total=100000, reserved=50000, committed=40000, amount=10000
        )
        assert ok is True
        assert reserved == 60000
    
    def test_reserve_one_rupee_over(self):
        ok, reserved, committed = reserve_budget_pure(
            budget_total=100000, reserved=50000, committed=40000, amount=10001
        )
        assert ok is False
    
    def test_reserve_no_budget_cap(self):
        ok, reserved, committed = reserve_budget_pure(
            budget_total=None, reserved=0, committed=0, amount=999999
        )
        assert ok is True
    
    def test_reserve_zero_amount(self):
        ok, reserved, committed = reserve_budget_pure(
            budget_total=100000, reserved=0, committed=0, amount=0
        )
        assert ok is True
        assert reserved == 0


class TestBudgetCommit:
    def test_commit_moves_from_reserved(self):
        reserved, committed = commit_budget_pure(
            reserved=30000, committed=20000, amount=10000
        )
        assert reserved == 20000
        assert committed == 30000
    
    def test_commit_full_reserved(self):
        reserved, committed = commit_budget_pure(
            reserved=10000, committed=0, amount=10000
        )
        assert reserved == 0
        assert committed == 10000


class TestBudgetRelease:
    def test_release_budget(self):
        reserved = release_budget_pure(reserved=30000, amount=10000)
        assert reserved == 20000
    
    def test_release_more_than_reserved(self):
        """Should floor at 0, not go negative."""
        reserved = release_budget_pure(reserved=5000, amount=10000)
        assert reserved == 0
    
    def test_release_zero(self):
        reserved = release_budget_pure(reserved=30000, amount=0)
        assert reserved == 30000


class TestBudgetScenarios:
    """Simulate real-world budget scenarios."""
    
    def test_multiple_influencers_accept(self):
        """Simulate 5 influencers accepting deals sequentially."""
        budget_total = 100000
        reserved = 0
        committed = 0
        
        # Reserve for 5 influencers at ₹15K each
        for i in range(5):
            ok, reserved, committed = reserve_budget_pure(
                budget_total, reserved, committed, 15000
            )
            assert ok is True
        
        assert reserved == 75000
        
        # 6th at ₹15K still fits (₹25K remaining)
        ok, reserved, committed = reserve_budget_pure(
            budget_total, reserved, committed, 15000
        )
        assert ok is True
        assert reserved == 90000

        # 7th at ₹15K should fail (₹10K remaining)
        ok, reserved, committed = reserve_budget_pure(
            budget_total, reserved, committed, 15000
        )
        assert ok is False
    
    def test_reserve_then_some_reject(self):
        """Reserve for 3, one rejects, freeing budget."""
        budget_total = 50000
        reserved = 0
        committed = 0
        
        # Reserve 3 × ₹15K
        for _ in range(3):
            ok, reserved, committed = reserve_budget_pure(
                budget_total, reserved, committed, 15000
            )
        assert ok is True
        assert reserved == 45000
        
        # Can't add 4th
        ok, _, _ = reserve_budget_pure(budget_total, reserved, committed, 15000)
        assert ok is False
        
        # One rejects — release their reservation
        reserved = release_budget_pure(reserved, 15000)
        assert reserved == 30000
        
        # Now 4th should work
        ok, reserved, committed = reserve_budget_pure(
            budget_total, reserved, committed, 15000
        )
        assert ok is True
    
    def test_full_lifecycle(self):
        """Reserve → Commit → track correctly."""
        budget_total = 100000
        reserved = 0
        committed = 0
        
        # Reserve ₹20K
        ok, reserved, committed = reserve_budget_pure(
            budget_total, reserved, committed, 20000
        )
        assert ok and reserved == 20000 and committed == 0
        
        # Commit ₹20K
        reserved, committed = commit_budget_pure(reserved, committed, 20000)
        assert reserved == 0 and committed == 20000
        
        # Reserve another ₹30K
        ok, reserved, committed = reserve_budget_pure(
            budget_total, reserved, committed, 30000
        )
        assert ok and reserved == 30000 and committed == 20000
        
        # Available should be ₹50K
        available = budget_total - reserved - committed
        assert available == 50000
