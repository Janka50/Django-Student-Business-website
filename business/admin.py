from django.contrib import admin
from .models import BusinessListing

# Register your models here.
@admin.register(BusinessListing)
class businesslistingadmin(admin.ModelAdmin):
    list_display=['name','contact_email','category','phone']
    list_filter=['category', 'is_approved']
    search_fields=['name', 'description']
    actions=['approve_listings']
    
    def approve_listings(self,request,queryset):
        queryset.update(is_approved=True)