from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ADUser:
    sam_account: str
    display_name: str
    email: str
    department: str
    title: str
    groups: list[str]
    enabled: bool
    last_logon: str


class ActiveDirectoryConnector:
    """Mock AD for local demos; optional LDAP mode for real domains."""

    def __init__(self) -> None:
        self.mode = os.getenv("AD_MODE", "mock").lower()
        self.mock_path = Path(os.getenv("MOCK_AD_PATH", "./data/mock_active_directory.json"))

    def list_users(self) -> list[ADUser]:
        if self.mode == "mock":
            return self._load_mock()
        return self._load_ldap()

    def get_user(self, sam_account: str) -> ADUser | None:
        sam = sam_account.lower()
        for user in self.list_users():
            if user.sam_account.lower() == sam:
                return user
        return None

    def users_in_group(self, group_name: str) -> list[ADUser]:
        return [u for u in self.list_users() if group_name in u.groups]

    def _load_mock(self) -> list[ADUser]:
        data = json.loads(self.mock_path.read_text(encoding="utf-8"))
        return [ADUser(**row) for row in data]

    def _load_ldap(self) -> list[ADUser]:
        try:
            from ldap3 import ALL, Connection, Server, SUBTREE
        except ImportError as exc:
            raise RuntimeError("Install ldap3 for AD_MODE=ldap") from exc

        server_url = os.getenv("LDAP_SERVER")
        base_dn = os.getenv("LDAP_BASE_DN")
        bind_user = os.getenv("LDAP_BIND_USER")
        bind_password = os.getenv("LDAP_BIND_PASSWORD")
        if not all([server_url, base_dn, bind_user, bind_password]):
            raise ValueError("Set LDAP_SERVER, LDAP_BASE_DN, LDAP_BIND_USER, LDAP_BIND_PASSWORD")

        server = Server(server_url, get_info=ALL)
        conn = Connection(server, bind_user, bind_password, auto_bind=True)
        conn.search(
            base_dn,
            "(objectClass=user)",
            search_scope=SUBTREE,
            attributes=["sAMAccountName", "displayName", "mail", "department", "title", "memberOf"],
        )
        users: list[ADUser] = []
        for entry in conn.entries:
            users.append(
                ADUser(
                    sam_account=str(entry.sAMAccountName),
                    display_name=str(entry.displayName),
                    email=str(entry.mail) if entry.mail else "",
                    department=str(entry.department) if entry.department else "",
                    title=str(entry.title) if entry.title else "",
                    groups=[str(g) for g in entry.memberOf] if entry.memberOf else [],
                    enabled=True,
                    last_logon="",
                )
            )
        return users
