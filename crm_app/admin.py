from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Record

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Role', {'fields': ('role',)}),
    )

@admin.register(Record)
class RecordAdmin(admin.ModelAdmin):
    list_display = ('username','user','verifier','bpo','sold_number','created_at')
    search_fields = ('username','verifier','bpo')
