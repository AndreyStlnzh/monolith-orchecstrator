import peewee

from ..db_connection import db

# is_portionable, weight_volume, price могут быть пустыми, 
# так как по эндпоинту /sync-classes бд будет пополняться данными,
# на основе нейронки. Заполняться будет dish_class и dish_name.
# Остальные данные - заполняются вручную, неизвестны заранее
class DishModel(peewee.Model):
    id = peewee.IntegerField(
        primary_key=True,
        unique=True,
        null=False,
    )

    dish_class = peewee.IntegerField(
        unique=True,
        null=False,
    )

    dish_name = peewee.CharField(
        unique=True,
        null=False,
        max_length=50,
    )

    is_portionable = peewee.BooleanField(
        null=True
    )

    weight_volume = peewee.IntegerField(
        null=True,
    )

    price = peewee.IntegerField(
        null=True,
    )

    class Meta:
        database = db
        db_table = "dish"

DishModel.create_table()
