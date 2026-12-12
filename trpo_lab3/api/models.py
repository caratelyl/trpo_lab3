from django.db import models


class User(models.Model):
    username = models.CharField(max_length=64, unique=True)
    password_hash = models.TextField()
    role = models.CharField(
        max_length=16,
        choices=[("admin", "admin"), ("user", "user")],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = '"auth"."users"'

    @property
    def is_authenticated(self):
        return True

    def __str__(self):
        return self.username


class Conversion(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.DO_NOTHING,
        db_column="user_id",
        related_name="conversions",
    )
    source_number = models.TextField()
    source_base = models.SmallIntegerField()
    target_base = models.SmallIntegerField()
    result = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = '"converter"."conversions"'
