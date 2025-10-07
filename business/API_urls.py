from django.urls import path
from.API_views import ApprovedBusinessListing,BusinessDetails



urlpatterns = [
    path('listings/', ApprovedBusinessListing.as_view(), name='api-listings'),
    path('listings/<int:pk>/', BusinessDetails.as_view(), name='api-listing-detail'),
]