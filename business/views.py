from django.shortcuts import render , redirect
from django.http import HttpResponse
from .models import BusinessListing,Favorite,StudentProfile
from django.db.models import  Q
from django.views.decorators.cache import cache_page
from django.core.paginator import Paginator
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from .forms import business_submissionform,StudentProfileForm, UserRegisterForm
from django.shortcuts import get_object_or_404

@cache_page(60 * 5)
# Create your views here.

def home(request):
    return render(request,"business/home.html")


#def submit_listing(request):
    if request.method == 'POST':
        form = business_submissionform(request.POST,request.FILES)
        if form.is_valid():
          business= form.save(commit=False)
          business.is_approved = False
          if request.user.is_authenticated:
            business.owner = request.user
          business.save()
        return redirect('submission_thanks')
        
    else:
        form=business_submissionform()
    return render(request, 'business/submit.html', {'form': form})
@login_required
def submit_listing(request):
    if request.method == 'POST':
        form = business_submissionform(request.POST, request.FILES)
        if form.is_valid():
            business = form.save(commit=False)
            business.is_approved = False
            business.owner = request.user  # Set owner BEFORE saving
            business.save()
            return redirect('submission_thanks')
    else:
        form = business_submissionform()
    
    return render(request, 'business/submit.html', {'form': form})

def submission_thanks(request):
    return render(request, 'business/thanks.html')

     
def business_directory(request):
    # Get query parameters
    query = request.GET.get('q')
    category = request.GET.get('category')
    
    # Base queryset
    listings = BusinessListing.objects.filter(is_approved=True)
    
    # Apply filters if query exists
    if query:
        listings = listings.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) 
        )
    
    # Apply category filter if specified and not 'all'
    if category and category != 'all':
        listings = listings.filter(category=category)
    
    # Pagination (always happens regardless of filters)
    paginator = Paginator(listings, 6)  # 6 per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    
    # Render template
    return render(request, 'business/directory.html', {
        'listings': listings,  # Note: You might want to use page_obj.object_list instead
        'selected_category': category,
        'query': query,
        'page_obj': page_obj
    })

    
def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('directory')
    else:
        form = UserCreationForm()

    return render(request, 'business/sign_up.html', {'form': form})



@login_required
def my_listings(request):
    listings = BusinessListing.objects.all()
    return render(request, 'business/dashboard.html', {'listings': listings})

@login_required
def edit_listing(request, pk):
    business = get_object_or_404(BusinessListing, pk=pk, owner=request.user)
    form = business_submissionform(request.POST or None, instance=business)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('my_listings')
    return render(request, 'business/edit_listing.html', {'form': form})


@login_required
def delete_listing(request, pk):
    business = get_object_or_404(BusinessListing, pk=pk, owner=request.user)
    business.delete()
    return redirect('my_listings')



def business_list(request):
    query = request.GET.get('q', '')
    listings = BusinessListing.objects.filter(is_approved=True)

    if query:
        listings = listings.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__icontains=query) 
        )

    return render(request, 'business/listings.html', {
        'listings': listings,
        'query': query
    })



def listing_detail(request, pk):
    listing = get_object_or_404(BusinessListing, pk=pk)
    is_favorite = listing.favorite_set.filter(user=request.user).exists() if request.user.is_authenticated else False
    return render(request, 'business/detaiListing.html', {
        'listing': listing,
        'is_favorite': is_favorite
    })

@login_required
def toggle_favorite(request, pk):
    listing = get_object_or_404(BusinessListing, pk=pk)
    favorite_obj, created = Favorite.objects.get_or_create(
        user=request.user,
        listings =listing
    )
    if not created:
        favorite_obj.delete()
    return redirect('listing_detail', pk=pk)


def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()  # creates the User
            login(request, user)  # optional: log in the user immediately
            return redirect("login")  # or wherever
    else:
        form = UserRegisterForm()
    return render(request, "business/register.html", {"form": form})




#def profile(request):
    if request.method == 'POST':
        profile_form = StudentProfileForm(request.POST, request.FILES, instance=request.user.studentprofile)
        if profile_form.is_valid():
            profile_form.save()
            return redirect('profile')
    else:
        profile_form = StudentProfileForm(instance=request.user.studentprofile)
    return render(request, 'business/profile.html', {'profile_form': profile_form})
@login_required
def profile(request):
    # Get existing profile or create new one
    student_profile, created = StudentProfile.objects.get_or_create(
        user=request.user,
        defaults={'business_name': f"{request.user.username}'s Business"}
    )
    
    if request.method == 'POST':
        profile_form = StudentProfileForm(request.POST, request.FILES, instance=student_profile)
        if profile_form.is_valid():
            profile_form.save()
            return redirect('profile')
    else:
        profile_form = StudentProfileForm(instance=student_profile)
    
    return render(request, 'business/profile.html', {'profile_form': profile_form})
   
    
    
