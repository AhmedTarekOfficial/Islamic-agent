"""Persistent SQLite conversation store for real user chat history."""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHAT_DB_PATH = Path(
    os.getenv("CHAT_HISTORY_DB", str(PROJECT_ROOT / "data" / "chat_history.db"))
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ChatStore:
    """Lightweight SQLite store for real user conversations and messages."""

    def __init__(self, db_path: str | Path = CHAT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id TEXT PRIMARY KEY,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    sources_json TEXT NOT NULL DEFAULT '[]',
                    attachments_json TEXT NOT NULL DEFAULT '[]',
                    tools_used_json TEXT NOT NULL DEFAULT '[]',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (conversation_id)
                        REFERENCES conversations(id)
                        ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS learner_profiles (
                    user_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL DEFAULT '',
                    level TEXT NOT NULL DEFAULT '',
                    preferred_language TEXT NOT NULL DEFAULT '',
                    interests_json TEXT NOT NULL DEFAULT '[]',
                    studied_topics_json TEXT NOT NULL DEFAULT '[]',
                    notes_json TEXT NOT NULL DEFAULT '[]',
                    updated_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_messages_conversation
                    ON messages (conversation_id, created_at);

                CREATE INDEX IF NOT EXISTS idx_conversations_updated
                    ON conversations (updated_at DESC);
                """
            )

    @staticmethod
    def _row_to_message(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "conversation_id": row["conversation_id"],
            "role": row["role"],
            "content": row["content"],
            "sources": json.loads(row["sources_json"] or "[]"),
            "attachments": json.loads(row["attachments_json"] or "[]"),
            "tools_used": json.loads(row["tools_used_json"] or "[]"),
            "created_at": row["created_at"],
        }

    def list_conversations(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT
                    c.id,
                    c.title,
                    c.created_at,
                    c.updated_at,
                    COUNT(m.id) AS message_count
                FROM conversations c
                LEFT JOIN messages m ON m.conversation_id = c.id
                GROUP BY c.id
                ORDER BY c.updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            {
                "id": row["id"],
                "title": row["title"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "message_count": int(row["message_count"]),
            }
            for row in rows
        ]

    def get_conversation(self, conversation_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            conv = conn.execute(
                "SELECT id, title, created_at, updated_at FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()
            if conv is None:
                return None

            msg_rows = conn.execute(
                """
                SELECT id, conversation_id, role, content,
                       sources_json, attachments_json, tools_used_json, created_at
                FROM messages
                WHERE conversation_id = ?
                ORDER BY rowid ASC
                """,
                (conversation_id,),
            ).fetchall()

        return {
            "id": conv["id"],
            "title": conv["title"],
            "created_at": conv["created_at"],
            "updated_at": conv["updated_at"],
            "messages": [self._row_to_message(row) for row in msg_rows],
        }

    def create_conversation(self, title: str) -> dict[str, Any]:
        conv_id = str(uuid.uuid4())
        now = _utc_now_iso()
        clean_title = title.strip()[:80] or "محادثة جديدة"
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO conversations (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (conv_id, clean_title, now, now),
            )
        return {
            "id": conv_id,
            "title": clean_title,
            "created_at": now,
            "updated_at": now,
        }

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        *,
        sources: list[dict[str, Any]] | None = None,
        attachments: list[dict[str, Any]] | None = None,
        tools_used: list[str] | None = None,
    ) -> dict[str, Any]:
        msg_id = str(uuid.uuid4())
        now = _utc_now_iso()
        sources_list = sources or []
        attachments_list = attachments or []
        tools_list = tools_used or []

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO messages (
                    id, conversation_id, role, content,
                    sources_json, attachments_json, tools_used_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    msg_id,
                    conversation_id,
                    role,
                    content,
                    json.dumps(sources_list, ensure_ascii=False),
                    json.dumps(attachments_list, ensure_ascii=False),
                    json.dumps(tools_list, ensure_ascii=False),
                    now,
                ),
            )
            conn.execute(
                "UPDATE conversations SET updated_at = ? WHERE id = ?",
                (now, conversation_id),
            )

        return {
            "id": msg_id,
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
            "sources": sources_list,
            "attachments": attachments_list,
            "tools_used": tools_list,
            "created_at": now,
        }

    def get_recent_history(
        self, conversation_id: str, limit: int = 12
    ) -> list[dict[str, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT role, content
                FROM (
                    SELECT role, content, rowid
                    FROM messages
                    WHERE conversation_id = ?
                    ORDER BY rowid DESC
                    LIMIT ?
                )
                ORDER BY rowid ASC
                """,
                (conversation_id, limit),
            ).fetchall()

        return [{"role": row["role"], "content": row["content"]} for row in rows]

    def delete_conversation(self, conversation_id: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM conversations WHERE id = ?",
                (conversation_id,),
            )
            return cursor.rowcount > 0

    # ------------------------------------------------------------------
    # Persistent cross-session learner profile (long-term user memory)
    # ------------------------------------------------------------------

    @staticmethod
    def _merge_unique(existing: list[str], additions: list[str], limit: int) -> list[str]:
        merged = list(existing)
        seen = {item.strip().lower() for item in merged if item.strip()}
        for raw in additions:
            cleaned = str(raw or "").strip()
            if cleaned and cleaned.lower() not in seen:
                seen.add(cleaned.lower())
                merged.append(cleaned)
        return merged[-limit:]

    def get_learner_profile(self, user_id: str) -> dict[str, Any]:
        uid = (user_id or "default_user").strip() or "default_user"
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT user_id, name, level, preferred_language,
                       interests_json, studied_topics_json, notes_json, updated_at
                FROM learner_profiles
                WHERE user_id = ?
                """,
                (uid,),
            ).fetchone()

        if row is None:
            return {
                "user_id": uid,
                "name": "",
                "level": "",
                "preferred_language": "",
                "interests": [],
                "studied_topics": [],
                "notes": [],
                "updated_at": "",
            }

        return {
            "user_id": row["user_id"],
            "name": row["name"],
            "level": row["level"],
            "preferred_language": row["preferred_language"],
            "interests": json.loads(row["interests_json"] or "[]"),
            "studied_topics": json.loads(row["studied_topics_json"] or "[]"),
            "notes": json.loads(row["notes_json"] or "[]"),
            "updated_at": row["updated_at"],
        }

    def update_learner_profile(
        self,
        user_id: str,
        *,
        name: str | None = None,
        level: str | None = None,
        preferred_language: str | None = None,
        add_interests: list[str] | None = None,
        add_studied_topics: list[str] | None = None,
        add_notes: list[str] | None = None,
    ) -> dict[str, Any]:
        profile = self.get_learner_profile(user_id)
        uid = profile["user_id"]

        if name is not None and name.strip():
            profile["name"] = name.strip()[:80]
        if level is not None and level.strip():
            profile["level"] = level.strip()[:40]
        if preferred_language is not None and preferred_language.strip():
            profile["preferred_language"] = preferred_language.strip()[:40]
        if add_interests:
            profile["interests"] = self._merge_unique(profile["interests"], add_interests, limit=12)
        if add_studied_topics:
            profile["studied_topics"] = self._merge_unique(
                profile["studied_topics"], add_studied_topics, limit=15
            )
        if add_notes:
            profile["notes"] = self._merge_unique(profile["notes"], add_notes, limit=10)

        now = _utc_now_iso()
        profile["updated_at"] = now

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO learner_profiles (
                    user_id, name, level, preferred_language,
                    interests_json, studied_topics_json, notes_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    name = excluded.name,
                    level = excluded.level,
                    preferred_language = excluded.preferred_language,
                    interests_json = excluded.interests_json,
                    studied_topics_json = excluded.studied_topics_json,
                    notes_json = excluded.notes_json,
                    updated_at = excluded.updated_at
                """,
                (
                    uid,
                    profile["name"],
                    profile["level"],
                    profile["preferred_language"],
                    json.dumps(profile["interests"], ensure_ascii=False),
                    json.dumps(profile["studied_topics"], ensure_ascii=False),
                    json.dumps(profile["notes"], ensure_ascii=False),
                    now,
                ),
            )

        return profile

    def format_learner_profile_for_prompt(self, user_id: str) -> str:
        """Format saved learner profile as a compact block for system prompt injection."""
        profile = self.get_learner_profile(user_id)
        lines: list[str] = []
        if profile["name"]:
            lines.append(f"- الاسم: {profile['name']}")
        if profile["level"]:
            lines.append(f"- المستوى العلمي: {profile['level']}")
        if profile["preferred_language"]:
            lines.append(f"- اللغة/الأسلوب المفضل: {profile['preferred_language']}")
        if profile["interests"]:
            lines.append(f"- الاهتمامات: {', '.join(profile['interests'])}")
        if profile["studied_topics"]:
            lines.append(f"- مواضيع درسها سابقاً: {', '.join(profile['studied_topics'])}")
        if profile["notes"]:
            lines.append(f"- ملاحظات محفوظة: {' | '.join(profile['notes'])}")
        return "\n".join(lines)


_store: ChatStore | None = None


def get_chat_store() -> ChatStore:
    global _store
    if _store is None:
        _store = ChatStore()
    return _store
