from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('user', 'User'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')

    def is_admin(self):
        return self.role == 'admin'

class Record(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='records')
    username = models.CharField(max_length=150)
    verifier = models.CharField(max_length=200, blank=True, null=True)
    bpo = models.CharField(max_length=200, blank=True, null=True)
    sold_number = models.PositiveIntegerField(default=0)
    extra_data = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} – {self.sold_number}"
