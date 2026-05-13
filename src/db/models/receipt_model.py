import datetime
import peewee
from ..db_connection import db


class ReceiptModel(peewee.Model):
    receipt_id = peewee.AutoField(
        primary_key=True,
    )

    created_at = peewee.DateTimeField(
        default=datetime.datetime.now,
    )

    class Meta:
        database = db
        db_table = "receipt"

ReceiptModel.create_table()
