#!/usr/bin/env python3
"""Print a simple AD summary report (groups, disabled accounts)."""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from src.ad_connector import ActiveDirectoryConnector  # noqa: E402


def main() -> None:
    ad = ActiveDirectoryConnector()
    users = ad.list_users()
    print(f"Active Directory report ({ad.mode} mode)")
    print(f"Total users: {len(users)}")
    disabled = [u for u in users if not u.enabled]
    print(f"Disabled accounts: {len(disabled)}")
    for u in disabled:
        print(f"  - {u.sam_account} ({u.display_name})")

    group_counts: Counter[str] = Counter()
    for u in users:
        for g in u.groups:
            group_counts[g] += 1
    print("\nGroup membership:")
    for group, count in group_counts.most_common():
        print(f"  {group}: {count} member(s)")


if __name__ == "__main__":
    main()
