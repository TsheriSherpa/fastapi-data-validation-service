"""Unit tests for validate_full_name, validate_email, and validate_phone."""

import pytest

from app.validators import validate_email, validate_full_name, validate_phone


# ─────────────────────────────────────────────────────────────────────────────
# Full Name
# ─────────────────────────────────────────────────────────────────────────────


class TestFullNameValid:
    """validate_full_name should return None for these inputs."""

    @pytest.mark.parametrize("name", [
        "John Smith",
        "Anne Marie",
        "Mary Jane Watson",
        # Hyphens
        "Anne-Marie O'Connor",
        "Jean-Pierre Tremblay",
        "Jean-Luc Picard",
        "Marc-André Pelletier",
        "Paul St-Laurent",
        # Apostrophes
        "Luc O'Brien",
        "René O'Connor",
        # French accents — full Latin-1 supplement range
        "Éric Lapointe",
        "André Bélanger",
        "François Tremblay",
        "Chloë Dubois",
        "Marc-André Pelletier",
        # Three-word names
        "Mary Jane Watson",
    ])
    def test_valid_names(self, name):
        """Valid names must return None."""
        assert validate_full_name(name) is None


class TestFullNameInvalid:
    """validate_full_name should return an error string for these inputs."""

    @pytest.mark.parametrize("name", [
        # Single name — no last name
        "Madonna",
        "John",
        "François",
        # Digits
        "John123 Doe",
        "François123 Tremblay",
        "123 John",
        # Special characters
        "John @ Doe",
        "François @ Tremblay",
        "John_Doe",
        "John Doe!",
        "John#Smith",
        "Mr. John Doe",
        # No space at all
        "JohnDoe",
        # Empty
        "",
        "   ",
    ])
    def test_invalid_names(self, name):
        """Invalid names must return a non-empty error string."""
        result = validate_full_name(name)
        assert result is not None
        assert isinstance(result, str)
        assert len(result) > 0


# ─────────────────────────────────────────────────────────────────────────────
# Email
# ─────────────────────────────────────────────────────────────────────────────


class TestEmailValid:
    """validate_email should return None for these inputs."""

    @pytest.mark.parametrize("email", [
        # Basic
        "john.smith@example.com",
        "johnsmith@example.com",
        "john_smith@example.com",
        "john-smith@example.com",
        "john+newsletter@example.com",
        "john.smith123@example.com",
        "j@example.com",
        # Canadian / French context
        "anne-marie.oconnor@test.ca",
        "francois.tremblay@test.ca",
        "chloe.dubois@test.ca",
        "luc.o'brien@example.com",
        # Tags and sorting
        "user.name+tag+sorting@example.com",
        # Hyphenated domain
        "firstname-lastname@test-domain.com",
        # Common TLDs
        "customer.service@example.org",
        "employee123@company.co",
        "admin@example.co.uk",
        "info@example.com.au",
        # Subdomain
        "person_01@sub.example.com",
        # Numbers in domain
        "user@mail2.example.com",
        # Common providers
        "user@gmail.com",
        "user@yahoo.com",
        "user@hotmail.com",
        "user@outlook.com",
        "user@icloud.com",
    ])
    def test_valid_emails(self, email):
        """Valid emails must return None."""
        assert validate_email(email) is None


class TestEmailInvalid:
    """validate_email should return an error string for these inputs."""

    @pytest.mark.parametrize("email", [
        # Missing parts
        "plainaddress",
        "@missingusername.com",
        "john@",
        "john@.com",
        "john@example",
        # Consecutive dots
        "john@example..com",
        "john..smith@example.com",
        "john@example..org",
        # Space
        "john@ example.com",
        # Invalid chars
        "john@example,com",
        "john@example!.com",
        # Double @
        "john@@example.com",
        # Domain hyphen rules
        "john@-example.com",
        "john@example-.com",
        # Empty
        "",
        "   ",
    ])
    def test_invalid_emails(self, email):
        """Invalid emails must return a non-empty error string."""
        result = validate_email(email)
        assert result is not None
        assert isinstance(result, str)
        assert len(result) > 0


# ─────────────────────────────────────────────────────────────────────────────
# Phone
# ─────────────────────────────────────────────────────────────────────────────


class TestPhoneValid:
    """validate_phone should return None for these inputs."""

    @pytest.mark.parametrize("phone", [
        # Raw 10 digits
        "4165551234",
        "6475559999",
        "5145551234",
        "8005551234",
        # Dashes
        "416-555-1234",
        "647-555-1234",
        "905-555-9999",
        "778-555-2222",
        "587-555-3333",
        # Dots
        "416.555.1234",
        # Parentheses
        "(416) 555-1234",
        "(416)555-1234",
        # Spaces
        "416 555 1234",
        "1 416 555 1234",
        # +1 prefix variants
        "+1 416 555 1234",
        "+1 (416) 555-1234",
        "+1-416-555-1234",
        "+1-647-555-2222",
        "+14165551234",
        # 1 prefix (no +)
        "1-416-555-1234",
        # Toll-free
        "800-555-1234",
        "888-555-0000",
        "877-555-1234",
        # Canadian area codes
        "226-555-1234",
        "289-555-1234",
        "343-555-1234",
        "438-555-1234",
        "450-555-1234",
        "604-555-1234",
        "403-555-1234",
        "825-555-1234",
        # US area codes
        "212-555-6789",
        "310-555-0000",
        "312-555-1234",
        "404-555-1234",
        "617-555-1234",
    ])
    def test_valid_phones(self, phone):
        """Valid phones must return None."""
        assert validate_phone(phone) is None


class TestPhoneInvalid:
    """validate_phone should return an error string for these inputs."""

    @pytest.mark.parametrize("phone", [
        # NANP violations — area/exchange starts with 0 or 1
        "000-000-0000",
        "111-111-1111",
        "(123) 555-1234",
        "+1 (123) 456-7890",
        "416-055-1234",
        "416-155-1234",
        "0001234567",
        # Looks like 10 digits but starts with 1 in area code
        "1234567890",
        # Too short
        "123",
        "416-555",
        "416555123",
        "416-555-123",
        # Too long
        "416-555-12345",
        "4165551234567",
        # International (non-NA)
        "+44 20 7946 0958",
        "+2 416 555 1234",
        "+33 1 42 86 83 26",
        # Letters
        "abcdefg",
        "416-abc-1234",
        # Unbalanced parentheses
        "(416 555-1234",
        "416) 555-1234",
        # Empty
        "",
        "   ",
    ])
    def test_invalid_phones(self, phone):
        """Invalid phones must return a non-empty error string."""
        result = validate_phone(phone)
        assert result is not None
        assert isinstance(result, str)
        assert len(result) > 0


# ─────────────────────────────────────────────────────────────────────────────
# Return-type contract
# ─────────────────────────────────────────────────────────────────────────────


class TestReturnTypeContract:
    """All validators must return None (pass) or str (fail)."""

    def test_name_returns_none_or_str(self):
        """validate_full_name return type is always None or str."""
        for value in ["John Smith", "Madonna", "", "François Tremblay"]:
            result = validate_full_name(value)
            assert result is None or isinstance(result, str)

    def test_email_returns_none_or_str(self):
        """validate_email return type is always None or str."""
        for value in ["user@example.com", "bad", "", "a..b@x.com"]:
            result = validate_email(value)
            assert result is None or isinstance(result, str)

    def test_phone_returns_none_or_str(self):
        """validate_phone return type is always None or str."""
        for value in ["416-555-1234", "000-000-0000", "", "abc"]:
            result = validate_phone(value)
            assert result is None or isinstance(result, str)
