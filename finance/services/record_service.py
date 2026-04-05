from finance.models import FinancialRecord


def list_active_records():
    return FinancialRecord.objects.filter(is_deleted=False).select_related("created_by")


def soft_delete_record(record: FinancialRecord):
    record.is_deleted = True
    record.save(update_fields=["is_deleted", "updated_at"])
