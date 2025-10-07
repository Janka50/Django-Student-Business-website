from rest_framework import generics
from .serializers import businessListingSerializer
from .models import BusinessListing

class ApprovedBusinessListing(generics.ListAPIView):
    queryset = BusinessListing.objects.filter(is_approved=True)
    serializer_class=businessListingSerializer
    
    
class BusinessDetails(generics.ListAPIView):
    queryset = BusinessListing.objects.filter(is_approved=True)
    serializer_class=businessListingSerializer