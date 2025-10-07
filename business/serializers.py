from rest_framework import serializers
from .models import BusinessListing


class businessListingSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessListing
        fields ='__all__'
        read_only_fields= ['is_approved','submitted_at']