from models import (
    FilterState,
    ListSnapshot,
    Transaction,
    TransactionItem,
)

_FILTER_ORDER = ("all", "credit", "debit")


class TransactionsList:
    """In-memory transaction history view with filtering and detached snapshots."""

    def __init__(self, transactions: list[Transaction]):
        self._active_filter: str = "all"
        self._records: list[tuple[str, int, str, str, str, str]] = []
        self.replaceTransactions(transactions)

    @staticmethod
    def _copy_records(
        transactions: list[Transaction],
    ) -> list[tuple[str, int, str, str, str, str]]:
        return [
            (
                txn.txnType,
                txn.id,
                txn.location.address,
                txn.location.city,
                txn.amount,
                txn.date,
            )
            for txn in transactions
        ]

    def selectFilter(self, filter: str) -> None:
        """Select the active transaction filter without altering stored records."""
        self._active_filter = filter

    def replaceTransactions(self, transactions: list[Transaction]) -> None:
        """Replace all stored transactions defensively while keeping the active filter."""
        self._records = self._copy_records(transactions)

    def snapshot(self) -> ListSnapshot:
        """Return a detached snapshot of the active filter, filter states, and items."""
        filters = [
            FilterState(filter=name, active=(name == self._active_filter))
            for name in _FILTER_ORDER
        ]
        items = [
            TransactionItem(
                id=item_id,
                address=address,
                city=city,
                amount=amount,
                date=date,
            )
            for txn_type, item_id, address, city, amount, date in self._records
            if self._active_filter == "all" or txn_type == self._active_filter
        ]
        return ListSnapshot(
            activeFilter=self._active_filter,
            filters=filters,
            items=items,
        )
