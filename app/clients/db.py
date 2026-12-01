import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.config import settings


class AssistantDB:
    def __init__(self):
        self.url = settings.db_url

    def connect(self) -> psycopg.Connection:
        return psycopg.connect(self.url, autocommit=True, row_factory=dict_row)

    def start_event(self, gmail_message_id: str) -> dict | None:
        """Claim a message. Returns None when it is already handled or in progress."""
        with self.connect() as conn:
            return conn.execute(
                """
                insert into events (gmail_message_id) values (%s)
                on conflict (gmail_message_id) do update
                set attempts = events.attempts + 1, status = 'processing', error = null
                where events.status = 'failed'
                returning id, attempts
                """,
                (gmail_message_id,),
            ).fetchone()

    def finish_event(self, event_id: int, status: str, result: dict) -> None:
        with self.connect() as conn:
            conn.execute(
                "update events set status = %s, result = %s, processed_at = now() where id = %s",
                (status, Jsonb(result), event_id),
            )

    def fail_event(self, event_id: int, error: str) -> None:
        with self.connect() as conn:
            conn.execute(
                "update events set status = 'failed', error = %s where id = %s",
                (error, event_id),
            )

    def upsert_ticket(self, gmail_thread_id: str, customer_email: str, subject: str) -> int:
        with self.connect() as conn:
            row = conn.execute(
                """
                insert into tickets (gmail_thread_id, customer_email, subject)
                values (%s, %s, %s)
                on conflict (gmail_thread_id) do update set updated_at = now()
                returning id
                """,
                (gmail_thread_id, customer_email, subject),
            ).fetchone()
            return row["id"]

    def update_ticket(self,
        ticket_id: int, status: str, category: str | None = None, proposed_action: str | None = None
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                update tickets
                set status = %s, category = coalesce(%s, category),
                    proposed_action = %s, updated_at = now()
                where id = %s
                """,
                (status, category, proposed_action, ticket_id),
            )

    def save_message(self,
        ticket_id: int, gmail_message_id: str, direction: str, from_address: str, body: str
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                insert into messages (ticket_id, gmail_message_id, direction, from_address, body)
                values (%s, %s, %s, %s, %s)
                on conflict (gmail_message_id) do nothing
                """,
                (ticket_id, gmail_message_id, direction, from_address, body),
            )
