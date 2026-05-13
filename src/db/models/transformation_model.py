import playhouse.postgres_ext as postgres

from ..db_connection import db


class TransformationModel(postgres.Model):
    id = postgres.AutoField(
        primary_key=True
    )
    
    transformation_mtx = postgres.ArrayField(
        field_class=postgres.FloatField,
        null=True,
    )

    class Meta:
        database = db
        table_name = "transformation"

TransformationModel.create_table()
