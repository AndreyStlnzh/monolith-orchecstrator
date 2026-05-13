import peewee
from ..db_connection import db
from .dish_model import DishModel
from .receipt_model import ReceiptModel
from src.constants import DishConstants


class OrderModel(peewee.Model):
    id = peewee.AutoField(
        primary_key=True,
        db_column="id",
        null=False,
    )

    receipt_id = peewee.ForeignKeyField(
        ReceiptModel,
        backref="orders",
        on_delete="cascade",
        on_update="cascade",
    )

    dish_class = peewee.ForeignKeyField(
        DishModel,
        to_field=DishModel.dish_class,
        backref='classes_in_order',
        db_column="dish_class",
        on_delete="cascade",
        on_update="cascade",
    )

    amount = peewee.FloatField(
        db_column="amount",
        constraints=[peewee.Check(f"amount > 0 AND amount <= {DishConstants.MAX_AMOUNT}")],
        null=False,
    )

    class Meta:
        database = db
        db_table = "order"


OrderModel.create_table()
