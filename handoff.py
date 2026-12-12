"""A deterministic receipt exchange with no external services."""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Receipt:
    task: str
    revision: str
    delivery: str
    result: str


class Ledger:
    def __init__(self, task: str, revision: str):
        if not task or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
            raise ValueError("Expected a task and a full Git revision")
        self.task = task
        self.revision = revision
        self.receipts: dict[str, Receipt] = {}

    def accept(self, receipt: Receipt) -> str:
        if (receipt.task, receipt.revision) != (self.task, self.revision):
            raise ValueError("Task or revision mismatch")
        if not receipt.delivery or receipt.result not in ("pass", "fail"):
            raise ValueError("Invalid receipt")
        if receipt.delivery in self.receipts:
            if self.receipts[receipt.delivery] != receipt:
                raise ValueError("Conflicting delivery")
            return "duplicate"
        self.receipts[receipt.delivery] = receipt
        return "accepted"


if __name__ == "__main__":
    ledger = Ledger("example", "a" * 40)
    message = Receipt(ledger.task, ledger.revision, "delivery-1", "pass")
    print(ledger.accept(message))
    print(ledger.accept(message))
