"""Generate a CSV file with mock records for stress-testing /validate.

About 80% of records are intentionally valid; the remaining 20% contain
deliberate errors so the client script exercises both code paths.
"""

import csv
import random
from pathlib import Path

# ---------------------------------------------------------------------------
# Name pools (includes French-accented names to test Unicode support)
# ---------------------------------------------------------------------------
FIRST_NAMES = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer",
    "Michael", "Linda", "William", "Barbara", "David", "Elizabeth",
    "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah",
    "Charles", "Karen", "François", "Chloë", "René", "Élise",
    "André", "Hélène", "Léo", "Anaïs", "Benoît", "Céleste",
    "Jean-Pierre", "Marie-Claire", "O'Brien", "MacDonald", "St-Laurent",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia",
    "Miller", "Davis", "Wilson", "Anderson", "Taylor", "Thomas",
    "Hernandez", "Moore", "Martin", "Jackson", "Thompson", "White",
    "Lopez", "Lee", "Tremblay", "Gagnon", "Côté", "Bouchard",
    "Roy", "Lefebvre", "O'Connor", "MacLeod", "Villeneuve", "Bélanger",
]

EMAIL_DOMAINS = [
    "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
    "icloud.com", "protonmail.com", "example.com",
]

AREA_CODES = [
    "416", "647", "437", "905", "289", "365",
    "514", "438", "450", "579",
    "604", "778", "236",
    "403", "587", "825",
    "212", "646", "332",
    "213", "310", "323",
]

PHONE_FORMATS = [
    "+1 ({area}) {mid}-{end}",
    "({area}) {mid}-{end}",
    "{area}-{mid}-{end}",
    "{area}.{mid}.{end}",
    "+1{area}{mid}{end}",
]


def random_name() -> str:
    """Return a random first + last name string."""
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def random_email(first: str, last: str) -> str:
    """Return a plausible email derived from first and last name."""
    safe_first = (
        first.encode("ascii", errors="ignore").decode().lower().strip("'- ")
        or "user"
    )
    safe_last = (
        last.encode("ascii", errors="ignore").decode().lower().strip("'- ")
        or "name"
    )
    sep = random.choice([".", "_", ""])
    tag = random.choice(["", str(random.randint(1, 99))])
    domain = random.choice(EMAIL_DOMAINS)
    return f"{safe_first}{sep}{safe_last}{tag}@{domain}"


def random_phone() -> str:
    """Return a random valid NANP-formatted phone number."""
    area = random.choice(AREA_CODES)
    mid = str(random.randint(200, 999))
    end = str(random.randint(1000, 9999))
    fmt = random.choice(PHONE_FORMATS)
    return fmt.format(area=area, mid=mid, end=end)


def bad_name() -> str:
    """Return a deliberately invalid name."""
    return random.choice([
        "Madonna",
        "John123 Doe",
        "Alice @ Wonderland",
        "",
        "Mr. John Doe",
    ])


def bad_email() -> str:
    """Return a deliberately invalid email."""
    return random.choice([
        "not-an-email",
        "missing@",
        "@nodomain.com",
        "spaces in@email.com",
        "",
    ])


def bad_phone() -> str:
    """Return a deliberately invalid phone number."""
    return random.choice([
        "123",
        "000-000-0000",
        "+44 20 7946 0958",
        "abcd-efg-hijk",
        "",
    ])


def generate(output_path: Path, total: int = 1_200) -> None:
    """Write *total* mock records to *output_path* as CSV."""
    rows = []
    for _ in range(total):
        is_valid = random.random() < 0.80

        name_parts = random_name().split(" ", 1)
        first, last = name_parts[0], name_parts[-1]

        if is_valid:
            name = random_name()
            email = random_email(first, last)
            phone = random_phone()
        else:
            which = random.choice(["name", "email", "phone", "all"])
            name = (
                random_name()
                if which not in ("name", "all")
                else bad_name()
            )
            email = (
                random_email(first, last)
                if which not in ("email", "all")
                else bad_email()
            )
            phone = (
                random_phone()
                if which not in ("phone", "all")
                else bad_phone()
            )

        rows.append({"full_name": name, "email": email, "phone": phone})

    random.shuffle(rows)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["full_name", "email", "phone"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} records → {output_path}")


if __name__ == "__main__":
    generate(Path(__file__).parent / "mock_data.csv")
