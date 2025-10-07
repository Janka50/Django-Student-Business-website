from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from .models import BusinessListing, Favorite, StudentProfile


class BusinessListingModelTest(TestCase):
    """Test cases for BusinessListing model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
    def test_business_listing_creation(self):
        """Test creating a business listing with all fields"""
        listing = BusinessListing.objects.create(
            name='Test Business',
            category='tech',
            description='A test business',
            contact_email='business@example.com',
            phone='1234567890',
            website='https://example.com',
            instagram='https://instagram.com/test',
            twitter='https://twitter.com/test',
            owner=self.user
        )
        self.assertEqual(listing.name, 'Test Business')
        self.assertEqual(listing.category, 'tech')
        self.assertEqual(listing.description, 'A test business')
        self.assertEqual(listing.contact_email, 'business@example.com')
        self.assertEqual(listing.phone, '1234567890')
        self.assertEqual(listing.website, 'https://example.com')
        self.assertTrue(listing.is_approved)  # Default is True
        self.assertEqual(listing.owner, self.user)
        self.assertIsNotNone(listing.submitted_at)
        
    def test_business_listing_string_representation(self):
        """Test the __str__ method of BusinessListing"""
        listing = BusinessListing.objects.create(
            name='My Amazing Business',
            category='tech',
            description='A test business',
            contact_email='business@example.com'
        )
        self.assertEqual(str(listing), 'My Amazing Business')
        
    def test_business_listing_required_fields(self):
        """Test that required fields are validated"""
        # Test missing name
        with self.assertRaises(ValidationError):
            listing = BusinessListing(
                category='tech',
                description='A test business',
                contact_email='business@example.com'
                # Missing name
            )
            listing.full_clean()
            
        # Test missing category
        with self.assertRaises(ValidationError):
            listing = BusinessListing(
                name='Test Business',
                description='A test business',
                contact_email='business@example.com'
                # Missing category
            )
            listing.full_clean()
            
        # Test missing description
        with self.assertRaises(ValidationError):
            listing = BusinessListing(
                name='Test Business',
                category='tech',
                contact_email='business@example.com'
                # Missing description
            )
            listing.full_clean()
            
        # Test missing contact_email
        with self.assertRaises(ValidationError):
            listing = BusinessListing(
                name='Test Business',
                category='tech',
                description='A test business'
                # Missing contact_email
            )
            listing.full_clean()
            
    def test_category_choices(self):
        """Test that only valid categories are accepted"""
        # Valid categories should work
        valid_categories = ['tech', 'fashion', 'food', 'services', 'others']
        for category in valid_categories:
            listing = BusinessListing(
                name='Test Business',
                category=category,
                description='A test business',
                contact_email='business@example.com'
            )
            # Should not raise ValidationError
            listing.full_clean()
            
        # Invalid category should raise ValidationError
        with self.assertRaises(ValidationError):
            listing = BusinessListing(
                name='Test Business',
                category='invalid_category',
                description='A test business',
                contact_email='business@example.com'
            )
            listing.full_clean()
            
    def test_optional_fields_can_be_blank(self):
        """Test that optional fields can be blank"""
        listing = BusinessListing.objects.create(
            name='Test Business',
            category='tech',
            description='A test business',
            contact_email='business@example.com',
            # Optional fields left blank
            phone='',
            website='',
            instagram='',
            twitter='',
            owner=None,
            image=None
        )
        self.assertEqual(listing.phone, '')
        self.assertEqual(listing.website, '')  # URLField with blank=True saves as empty string
        self.assertEqual(listing.instagram, '')
        self.assertEqual(listing.twitter, '')
        self.assertIsNone(listing.owner)
        self.assertFalse(listing.image)  # ImageField without file should be falsy
        
    def test_is_approved_default_value(self):
        """Test that is_approved defaults to True"""
        listing = BusinessListing.objects.create(
            name='Test Business',
            category='tech',
            description='A test business',
            contact_email='business@example.com'
        )
        self.assertTrue(listing.is_approved)
        
    def test_email_validation(self):
        """Test that contact_email field validates email format"""
        with self.assertRaises(ValidationError):
            listing = BusinessListing(
                name='Test Business',
                category='tech',
                description='A test business',
                contact_email='invalid-email-format'
            )
            listing.full_clean()
            
    def test_url_field_validation(self):
        """Test that URL fields validate URL format"""
        # Test invalid website URL
        with self.assertRaises(ValidationError):
            listing = BusinessListing(
                name='Test Business',
                category='tech',
                description='A test business',
                contact_email='business@example.com',
                website='not-a-valid-url'
            )
            listing.full_clean()
            
        # Test valid website URL
        listing = BusinessListing(
            name='Test Business',
            category='tech',
            description='A test business',
            contact_email='business@example.com',
            website='https://validurl.com'
        )
        listing.full_clean()  # Should not raise ValidationError
        
    def test_foreign_key_cascade_delete(self):
        """Test that deleting a user cascades to delete their business listings"""
        user = User.objects.create_user(username='deleteuser', password='pass123')
        listing = BusinessListing.objects.create(
            name='Test Business',
            category='tech',
            description='A test business',
            contact_email='business@example.com',
            owner=user
        )
        
        # Verify listing exists
        self.assertTrue(BusinessListing.objects.filter(name='Test Business').exists())
        
        # Delete the user
        user.delete()
        
        # Verify listing is also deleted
        self.assertFalse(BusinessListing.objects.filter(name='Test Business').exists())


class FavoriteModelTest(TestCase):
    """Test cases for Favorite model"""
    
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            username='user2', 
            password='testpass123'
        )
        self.listing = BusinessListing.objects.create(
            name='Test Business',
            category='tech',
            description='A test business',
            contact_email='business@example.com'
        )
        
    def test_favorite_creation(self):
        """Test creating a favorite"""
        favorite = Favorite.objects.create(
            user=self.user1,
            listings=self.listing
        )
        self.assertEqual(favorite.user, self.user1)
        self.assertEqual(favorite.listings, self.listing)
        
    def test_favorite_string_representation(self):
        """Test the __str__ method of Favorite"""
        favorite = Favorite.objects.create(
            user=self.user1,
            listings=self.listing
        )
        expected_string = f"{self.user1.username} - {self.listing.name}"
        self.assertEqual(str(favorite), expected_string)
        
    def test_unique_together_constraint(self):
        """Test that a user can't favorite the same listing twice"""
        # Create first favorite
        Favorite.objects.create(user=self.user1, listings=self.listing)
        
        # Try to create duplicate favorite - should raise IntegrityError
        with self.assertRaises(IntegrityError):
            Favorite.objects.create(user=self.user1, listings=self.listing)
            
    def test_different_users_can_favorite_same_listing(self):
        """Test that different users can favorite the same listing"""
        favorite1 = Favorite.objects.create(user=self.user1, listings=self.listing)
        favorite2 = Favorite.objects.create(user=self.user2, listings=self.listing)
        
        self.assertEqual(Favorite.objects.count(), 2)
        self.assertNotEqual(favorite1.user, favorite2.user)
        self.assertEqual(favorite1.listings, favorite2.listings)
        
    def test_same_user_can_favorite_different_listings(self):
        """Test that the same user can favorite multiple different listings"""
        listing2 = BusinessListing.objects.create(
            name='Another Business',
            category='fashion',
            description='Another test business',
            contact_email='another@example.com'
        )
        
        favorite1 = Favorite.objects.create(user=self.user1, listings=self.listing)
        favorite2 = Favorite.objects.create(user=self.user1, listings=listing2)
        
        self.assertEqual(Favorite.objects.filter(user=self.user1).count(), 2)
        
    def test_cascade_delete_user(self):
        """Test that deleting a user cascades to delete their favorites"""
        Favorite.objects.create(user=self.user1, listings=self.listing)
        
        # Verify favorite exists
        self.assertTrue(Favorite.objects.filter(user=self.user1).exists())
        
        # Delete the user
        self.user1.delete()
        
        # Verify favorite is also deleted
        self.assertFalse(Favorite.objects.filter(listings=self.listing).exists())
        
    def test_cascade_delete_listing(self):
        """Test that deleting a listing cascades to delete its favorites"""
        Favorite.objects.create(user=self.user1, listings=self.listing)
        
        # Verify favorite exists
        self.assertTrue(Favorite.objects.filter(listings=self.listing).exists())
        
        # Delete the listing
        self.listing.delete()
        
        # Verify favorite is also deleted
        self.assertFalse(Favorite.objects.filter(user=self.user1).exists())


class StudentProfileModelTest(TestCase):
    """Test cases for StudentProfile model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        # Delete any auto-created profile if it exists (in case you have signals)
        StudentProfile.objects.filter(user=self.user).delete()
        
    def test_student_profile_creation(self):
        """Test creating a student profile"""
        profile = StudentProfile.objects.create(
            user=self.user,
            business_name='My Student Business',
            business_description='Description here',
            phone_number='1234567890',
            website='https://example.com'
        )
        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.business_name, 'My Student Business')
        self.assertEqual(profile.business_description, 'Description here')
        self.assertEqual(profile.phone_number, '1234567890')
        self.assertEqual(profile.website, 'https://example.com')
        
    def test_student_profile_string_representation(self):
        """Test the __str__ method of StudentProfile"""
        profile = StudentProfile.objects.create(
            user=self.user,
            business_name='My Amazing Startup'
        )
        expected_string = f"{self.user.username} - My Amazing Startup"
        self.assertEqual(str(profile), expected_string)
        
    def test_one_to_one_relationship(self):
        """Test that each user can have only one student profile"""
        # Create first profile
        StudentProfile.objects.create(
            user=self.user,
            business_name='Business 1'
        )
        
        # Try to create second profile for same user - should raise IntegrityError
        with self.assertRaises(IntegrityError):
            StudentProfile.objects.create(
                user=self.user,
                business_name='Business 2'
            )
            
    def test_required_fields(self):
        """Test that required fields are validated"""
        # Test missing business_name
        with self.assertRaises(ValidationError):
            profile = StudentProfile(
                user=self.user
                # Missing business_name
            )
            profile.full_clean()
            
    def test_optional_fields_can_be_blank(self):
        """Test that optional fields can be blank or null"""
        profile = StudentProfile.objects.create(
            user=self.user,
            business_name='My Business',
            # Optional fields left blank/null
            business_description=None,
            phone_number=None,
            website=None
        )
        self.assertEqual(profile.business_name, 'My Business')
        self.assertIsNone(profile.business_description)
        self.assertIsNone(profile.phone_number)
        self.assertIsNone(profile.website)
        
    def test_cascade_delete_user(self):
        """Test that deleting a user cascades to delete their student profile"""
        user = User.objects.create_user(username='deleteuser', password='pass123')
        StudentProfile.objects.filter(user=user).delete()  # Clear any auto-created profile
        
        profile = StudentProfile.objects.create(
            user=user,
            business_name='Test Business'
        )
        
        # Verify profile exists
        self.assertTrue(StudentProfile.objects.filter(user=user).exists())
        
        # Delete the user
        user.delete()
        
        # Verify profile is also deleted
        self.assertFalse(StudentProfile.objects.filter(business_name='Test Business').exists())
        
    def test_url_field_validation(self):
        """Test that website field validates URL format"""
        # Test invalid URL
        with self.assertRaises(ValidationError):
            profile = StudentProfile(
                user=self.user,
                business_name='My Business',
                website='not-a-valid-url'
            )
            profile.full_clean()
            
        # Test valid URL
        profile = StudentProfile(
            user=self.user,
            business_name='My Business',
            website='https://validwebsite.com'
        )
        profile.full_clean()  # Should not raise ValidationError

from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from io import BytesIO
from .models import BusinessListing, StudentProfile
from .forms import business_submissionform, UserRegisterForm, StudentProfileForm


class BusinessSubmissionFormTest(TestCase):
    """Test cases for business_submissionform"""
    
    def test_form_with_valid_data(self):
        """Test form with all valid data"""
        form_data = {
            'name': 'Test Business',
            'category': 'tech',
            'description': 'A great technology business',
            'contact_email': 'test@example.com',
            'phone': '1234567890',
            'website': 'https://example.com',
            'instagram': 'https://instagram.com/testbusiness',
            'twitter': 'https://twitter.com/testbusiness'
        }
        form = business_submissionform(data=form_data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.errors, {})
        
    def test_form_with_minimal_required_data(self):
        """Test form with only required fields"""
        form_data = {
            'name': 'Minimal Business',
            'category': 'services',
            'description': 'A simple service business',
            'contact_email': 'minimal@example.com'
        }
        form = business_submissionform(data=form_data)
        self.assertTrue(form.is_valid())
        
    def test_form_missing_required_fields(self):
        """Test form with missing required fields"""
        # Missing name
        form_data = {
            'category': 'tech',
            'description': 'A business without name',
            'contact_email': 'test@example.com'
        }
        form = business_submissionform(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)
        
        # Missing category
        form_data = {
            'name': 'Test Business',
            'description': 'A business without category',
            'contact_email': 'test@example.com'
        }
        form = business_submissionform(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('category', form.errors)
        
        # Missing description
        form_data = {
            'name': 'Test Business',
            'category': 'tech',
            'contact_email': 'test@example.com'
        }
        form = business_submissionform(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('description', form.errors)
        
        # Missing contact_email
        form_data = {
            'name': 'Test Business',
            'category': 'tech',
            'description': 'A business without email'
        }
        form = business_submissionform(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('contact_email', form.errors)
        
    def test_form_invalid_email_format(self):
        """Test form with invalid email format"""
        form_data = {
            'name': 'Test Business',
            'category': 'tech',
            'description': 'A great business',
            'contact_email': 'invalid-email-format'
        }
        form = business_submissionform(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('contact_email', form.errors)
        
    def test_form_invalid_url_formats(self):
        """Test form with invalid URL formats"""
        # Invalid website URL
        form_data = {
            'name': 'Test Business',
            'category': 'tech',
            'description': 'A great business',
            'contact_email': 'test@example.com',
            'website': 'not-a-valid-url'
        }
        form = business_submissionform(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('website', form.errors)
        
        # Invalid Instagram URL
        form_data = {
            'name': 'Test Business',
            'category': 'tech',
            'description': 'A great business',
            'contact_email': 'test@example.com',
            'instagram': 'invalid-instagram-url'
        }
        form = business_submissionform(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('instagram', form.errors)
        
    def test_form_valid_category_choices(self):
        """Test that all valid category choices work"""
        valid_categories = ['tech', 'fashion', 'food', 'services', 'others']
        
        for category in valid_categories:
            form_data = {
                'name': f'Test {category.title()} Business',
                'category': category,
                'description': f'A great {category} business',
                'contact_email': 'test@example.com'
            }
            form = business_submissionform(data=form_data)
            self.assertTrue(form.is_valid(), f"Category '{category}' should be valid")
            
    def test_form_invalid_category_choice(self):
        """Test form with invalid category choice"""
        form_data = {
            'name': 'Test Business',
            'category': 'invalid_category',
            'description': 'A great business',
            'contact_email': 'test@example.com'
        }
        form = business_submissionform(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('category', form.errors)
        
    def test_form_with_image_upload(self):
        """Test form with valid image upload"""
        # Create a simple test image
        image = Image.new('RGB', (100, 100), color='red')
        image_file = BytesIO()
        image.save(image_file, 'JPEG')
        image_file.seek(0)
        
        uploaded_file = SimpleUploadedFile(
            "test_image.jpg",
            image_file.read(),
            content_type="image/jpeg"
        )
        
        form_data = {
            'name': 'Test Business',
            'category': 'tech',
            'description': 'A great business with image',
            'contact_email': 'test@example.com'
        }
        
        form = business_submissionform(data=form_data, files={'image': uploaded_file})
        self.assertTrue(form.is_valid())
        
    def test_form_save_method(self):
        """Test that the form can save data correctly"""
        form_data = {
            'name': 'Saveable Business',
            'category': 'fashion',
            'description': 'A business that can be saved',
            'contact_email': 'save@example.com',
            'phone': '9876543210',
            'website': 'https://saveable.com'
        }
        
        form = business_submissionform(data=form_data)
        self.assertTrue(form.is_valid())
        
        # Save the form
        business = form.save()
        
        # Verify the business was created correctly
        self.assertEqual(business.name, 'Saveable Business')
        self.assertEqual(business.category, 'fashion')
        self.assertEqual(business.description, 'A business that can be saved')
        self.assertEqual(business.contact_email, 'save@example.com')
        self.assertEqual(business.phone, '9876543210')
        self.assertEqual(business.website, 'https://saveable.com')
        
    def test_form_widgets(self):
        """Test that form widgets are properly configured"""
        form = business_submissionform()
        
        # Check that description widget is a textarea with 4 rows
        self.assertEqual(form.fields['description'].widget.attrs.get('rows'), 4)
        
        # Check that category widget has the form-control class
        self.assertEqual(form.fields['category'].widget.attrs.get('class'), 'form-control')
        
    def test_form_field_labels(self):
        """Test that form fields have appropriate labels"""
        form = business_submissionform()
        
        # Test that fields exist and can be accessed
        self.assertIn('name', form.fields)
        self.assertIn('category', form.fields)
        self.assertIn('description', form.fields)
        self.assertIn('contact_email', form.fields)
        self.assertIn('phone', form.fields)
        self.assertIn('website', form.fields)
        self.assertIn('instagram', form.fields)
        self.assertIn('twitter', form.fields)
        self.assertIn('image', form.fields)


class UserRegisterFormTest(TestCase):
    """Test cases for UserRegisterForm"""
    
    def test_form_with_valid_data(self):
        """Test form with valid registration data"""
        form_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.errors, {})
        
    def test_form_password_mismatch(self):
        """Test form with mismatched passwords"""
        form_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'complexpassword123',
            'password2': 'differentpassword123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password2', form.errors)
        
    def test_form_duplicate_username(self):
        """Test form with duplicate username"""
        # Create a user first
        User.objects.create_user(
            username='existinguser',
            email='existing@example.com',
            password='password123'
        )
        
        form_data = {
            'username': 'existinguser',
            'email': 'newemail@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
        
    def test_form_missing_required_fields(self):
        """Test form with missing required fields"""
        # Missing username
        form_data = {
            'email': 'test@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
        
        # Missing email
        form_data = {
            'username': 'testuser',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        
        # Missing passwords
        form_data = {
            'username': 'testuser',
            'email': 'test@example.com'
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password1', form.errors)
        self.assertIn('password2', form.errors)
        
    def test_form_invalid_email_format(self):
        """Test form with invalid email format"""
        form_data = {
            'username': 'testuser',
            'email': 'invalid-email-format',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        
    def test_form_weak_password(self):
        """Test form with weak password (Django's built-in validation)"""
        form_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': '123',  # Too short and common
            'password2': '123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        # Password validation errors could be in password1 or password2
        self.assertTrue('password1' in form.errors or 'password2' in form.errors)
        
    def test_form_save_method(self):
        """Test that the form can save a new user correctly"""
        form_data = {
            'username': 'saveableuser',
            'email': 'saveable@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        }
        
        form = UserRegisterForm(data=form_data)
        self.assertTrue(form.is_valid())
        
        # Save the form
        user = form.save()
        
        # Verify the user was created correctly
        self.assertEqual(user.username, 'saveableuser')
        self.assertEqual(user.email, 'saveable@example.com')
        self.assertTrue(user.check_password('complexpassword123'))
        
        # Verify user exists in database
        saved_user = User.objects.get(username='saveableuser')
        self.assertEqual(saved_user.email, 'saveable@example.com')
        
    def test_form_widget_classes(self):
        """Test that form widgets have the correct CSS classes"""
        form = UserRegisterForm()
        
        # Check widget classes (based on your form definition)
        self.assertEqual(form.fields['username'].widget.attrs.get('class'), 'input')
        self.assertEqual(form.fields['email'].widget.attrs.get('class'), 'input')
        self.assertEqual(form.fields['password1'].widget.attrs.get('class'), ' input')  # Note the space
        self.assertEqual(form.fields['password2'].widget.attrs.get('class'), 'input')
        
    def test_form_field_types(self):
        """Test that form fields are of correct types"""
        form = UserRegisterForm()
        
        self.assertIn('username', form.fields)
        self.assertIn('email', form.fields)
        self.assertIn('password1', form.fields)
        self.assertIn('password2', form.fields)


class StudentProfileFormTest(TestCase):
    """Test cases for StudentProfileForm"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        # Clear any auto-created profile
        StudentProfile.objects.filter(user=self.user).delete()
        
    def test_form_with_valid_data(self):
        """Test form with all valid data"""
        form_data = {
            'business_name': 'My Amazing Business',
            'business_description': 'This is a comprehensive description of my business',
            'phone_number': '1234567890',
            'website': 'https://myamazingbusiness.com'
        }
        form = StudentProfileForm(data=form_data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.errors, {})
        
    def test_form_with_minimal_required_data(self):
        """Test form with only required field (business_name)"""
        form_data = {
            'business_name': 'Minimal Business'
        }
        form = StudentProfileForm(data=form_data)
        self.assertTrue(form.is_valid())
        
    def test_form_missing_required_business_name(self):
        """Test that business_name is required"""
        form_data = {
            'business_description': 'Great business description',
            'phone_number': '1234567890',
            'website': 'https://example.com'
        }
        form = StudentProfileForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('business_name', form.errors)
        
    def test_form_empty_business_name(self):
        """Test form with empty business_name"""
        form_data = {
            'business_name': '',
            'business_description': 'Great business description'
        }
        form = StudentProfileForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('business_name', form.errors)
        
    def test_form_optional_fields_blank(self):
        """Test that optional fields can be blank"""
        form_data = {
            'business_name': 'My Business',
            'business_description': '',
            'phone_number': '',
            'website': ''
        }
        form = StudentProfileForm(data=form_data)
        self.assertTrue(form.is_valid())
        
    def test_form_invalid_website_url(self):
        """Test form with invalid website URL"""
        form_data = {
            'business_name': 'My Business',
            'website': 'not-a-valid-url'
        }
        form = StudentProfileForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('website', form.errors)
        
    def test_form_valid_website_urls(self):
        """Test form with various valid website URL formats"""
        valid_urls = [
            'https://example.com',
            'http://example.com',
            'https://www.example.com',
            'https://subdomain.example.com',
            'https://example.com/path/to/page'
        ]
        
        for url in valid_urls:
            form_data = {
                'business_name': 'My Business',
                'website': url
            }
            form = StudentProfileForm(data=form_data)
            self.assertTrue(form.is_valid(), f"URL '{url}' should be valid")
            
    def test_form_save_method_new_profile(self):
        """Test saving form to create new profile"""
        form_data = {
            'business_name': 'New Profile Business',
            'business_description': 'This is a new profile',
            'phone_number': '9876543210',
            'website': 'https://newprofile.com'
        }
        
        form = StudentProfileForm(data=form_data)
        self.assertTrue(form.is_valid())
        
        # Save without commit to set user
        profile = form.save(commit=False)
        profile.user = self.user
        profile.save()
        
        # Verify the profile was created correctly
        self.assertEqual(profile.business_name, 'New Profile Business')
        self.assertEqual(profile.business_description, 'This is a new profile')
        self.assertEqual(profile.phone_number, '9876543210')
        self.assertEqual(profile.website, 'https://newprofile.com')
        self.assertEqual(profile.user, self.user)
        
    def test_form_save_method_update_existing(self):
        """Test saving form to update existing profile"""
        # Create existing profile
        existing_profile = StudentProfile.objects.create(
            user=self.user,
            business_name='Old Business Name',
            business_description='Old description'
        )
        
        form_data = {
            'business_name': 'Updated Business Name',
            'business_description': 'Updated description',
            'phone_number': '5555555555',
            'website': 'https://updated.com'
        }
        
        form = StudentProfileForm(data=form_data, instance=existing_profile)
        self.assertTrue(form.is_valid())
        
        # Save the form
        updated_profile = form.save()
        
        # Verify the profile was updated correctly
        self.assertEqual(updated_profile.business_name, 'Updated Business Name')
        self.assertEqual(updated_profile.business_description, 'Updated description')
        self.assertEqual(updated_profile.phone_number, '5555555555')
        self.assertEqual(updated_profile.website, 'https://updated.com')
        self.assertEqual(updated_profile.user, self.user)
        
        # Verify it's the same profile object
        self.assertEqual(updated_profile.id, existing_profile.id)
        
    def test_form_field_existence(self):
        """Test that all expected fields exist in the form"""
        form = StudentProfileForm()
        
        expected_fields = ['business_name', 'business_description', 'phone_number', 'website']
        for field_name in expected_fields:
            self.assertIn(field_name, form.fields, f"Field '{field_name}' should exist in the form")
            
    def test_form_max_length_validation(self):
        """Test that form respects model field max_length constraints"""
        # Test business_name max length (200 chars)
        long_business_name = 'A' * 201  # Exceeds 200 character limit
        form_data = {
            'business_name': long_business_name
        }
        form = StudentProfileForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('business_name', form.errors)
        
        # Test phone_number max length (20 chars)
        long_phone = '1' * 21  # Exceeds 20 character limit
        form_data = {
            'business_name': 'Valid Business',
            'phone_number': long_phone
        }
        form = StudentProfileForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('phone_number', form.errors)
        

# business/tests.py  (or business/tests_views.py)
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from business.models import BusinessListing, Favorite, StudentProfile
from urllib.parse import urlparse, parse_qs


class ViewTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser", password="password123"
        )

        # Make sure required model fields match your BusinessListing model
        self.business = BusinessListing.objects.create(
            name="Campus Café",
            description="Best café on campus",
            category="Food",
            contact_email="cafe@example.com",
            phone="123456789",
            website="http://cafe.example.com",
            instagram="http://instagram.com/cafe",
            twitter="http://twitter.com/cafe",
            is_approved=True,
            owner=self.user
        )

    def test_home_view(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "business/home.html")

    def test_submit_listing_requires_login(self):
        """
        Anonymous users should be redirected to the login page with a 'next' param.
        Don't hardcode the login path; read it via reverse('login').
        """
        response = self.client.get(reverse("submit_listing"))
        # should redirect (302) to login
        self.assertEqual(response.status_code, 302)

        parsed = urlparse(response.url)
        # path should start with the login url
        self.assertEqual(parsed.path, reverse("login"))

        qs = parse_qs(parsed.query)
        # 'next' query param should equal the originally requested path
        self.assertEqual(qs.get("next", [None])[0], reverse("submit_listing"))

    def test_submit_listing_authenticated_post(self):
        """
        Logged in user posts a full valid form -> redirect on success and object created.
        Make sure to send all required fields for your ModelForm.
        """
        self.client.login(username="testuser", password="password123")
        form_data = {
            "name": "Bookstore",
            "description": "Best books on campus",
            "category": "Food",
            "contact_email": "books@example.com",
            "phone": "987654321",
            "website": "http://bookstore.example.com",
            "instagram": "http://instagram.com/bookstore",
            "twitter": "http://twitter.com/bookstore",
            # If you have any other required fields add them here
        }
        response = self.client.post(reverse("submit_listing"), data=form_data, follow=False)
        # After successful POST the view should redirect (302)
        self.assertEqual(response.status_code, 302)
        # Confirm the listing was created
        self.assertTrue(BusinessListing.objects.filter(name="Bookstore").exists())

    def test_submission_thanks_view(self):
        response = self.client.get(reverse("submission_thanks"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "business/thanks.html")

    def test_business_directory_view(self):
        response = self.client.get(reverse("directory"))
        self.assertEqual(response.status_code, 200)
        # The approved business created in setUp should appear
        self.assertContains(response, "Campus Café")

    def test_signup_view(self):
        response = self.client.post(reverse("signup"), {
            "username": "newuser",
            "password1": "ComplexPass123",
            "password2": "ComplexPass123"
        })
        # sign up view redirects on success -> 302
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_my_listings_requires_login(self):
        """
        Anonymous user should be redirected to login when visiting 'my_listings'.
        Use reverse('my_listings') to compute expected next.
        """
        response = self.client.get(reverse("my_listings"))
        self.assertEqual(response.status_code, 302)
        parsed = urlparse(response.url)
        self.assertEqual(parsed.path, reverse("login"))
        qs = parse_qs(parsed.query)
        self.assertEqual(qs.get("next", [None])[0], reverse("my_listings"))

    def test_listing_detail_view(self):
        response = self.client.get(reverse("listing_detail", args=[self.business.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Campus Café")

    def test_toggle_favorite_add_and_remove(self):
        # ensure the toggle favorite uses POST or GET as in your project (you used login_required)
        self.client.login(username="testuser", password="password123")
        response = self.client.post(reverse("toggle_favorite", args=[self.business.pk]))
        # If view redirects after toggling:
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Favorite.objects.filter(user=self.user, listings=self.business).exists())

        # call again to remove
        self.client.post(reverse("toggle_favorite", args=[self.business.pk]))
        self.assertFalse(Favorite.objects.filter(user=self.user, listings=self.business).exists())

    def test_register_view(self):
        response = self.client.post(reverse("register"), {
            "username": "anotheruser",
            "email": "another@example.com",
            "password1": "ComplexPass123",
            "password2": "ComplexPass123",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="anotheruser").exists())

    def test_profile_view_get_and_post(self):
        self.client.login(username="testuser", password="password123")
        # GET profile
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)

        # POST update - ensure you send all required profile fields
        response = self.client.post(reverse("profile"), {
            "business_name": "Updated Biz",
            "business_description": "New description",
            "phone_number": "000111222",
            "website": "http://updated.com"
        })
        # redirect on success
        self.assertEqual(response.status_code, 302)

        profile = StudentProfile.objects.get(user=self.user)
        self.assertEqual(profile.business_name, "Updated Biz")
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from business.models import BusinessListing

class ViewTests(TestCase):

    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(username="testuser", password="password123")

    def test_submit_listing_authenticated_post(self):
        """Logged in user posts a full valid form -> redirect on success and object created."""
        self.client.login(username="testuser", password="password123")

        url = reverse("submit_listing")

        form_data = {
            "name": "Campus Bookstore",
            "description": "Best bookstore on campus with affordable academic books.",
            "category": "Education",  # must match your model choices
            "contact_email": "books@example.com",
            "phone": "08012345678",
            "website": "http://bookstore.example.com",
            "instagram": "http://instagram.com/bookstore",
            "twitter": "http://twitter.com/bookstore",
        }

        response = self.client.post(url, form_data, follow=False)

        # Expect a redirect after successful save
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("submission_thanks"))

        # Verify the object was actually created
        self.assertEqual(BusinessListing.objects.count(), 1)
        business = BusinessListing.objects.first()
        self.assertEqual(business.name, "Campus Bookstore")
        self.assertEqual(business.owner, self.user)
        self.assertFalse(business.is_approved)  # default until admin approves

def test_submit_listing_authenticated_post(self):
    self.client.login(username="testuser", password="pass1234")
    form_data = {
        "name": "My Business",
        "category": "tech",  # must match one of CATEGORY_CHOICES keys
        "description": "This is a test business description.",
        "contact_email": "test@example.com",
        "phone": "1234567890",
        "website": "https://example.com",
        "instagram": "https://instagram.com/testbiz",
        "twitter": "https://twitter.com/testbiz",
    }
    response = self.client.post(reverse("submit_listing"), form_data, follow=True)

    # ✅ Check for redirect
    self.assertEqual(response.status_code, 200)
    self.assertRedirects(response, reverse("submission_thanks"))

    # ✅ Verify object was created
    self.assertEqual(BusinessListing.objects.count(), 1)
    biz = BusinessListing.objects.first()
    self.assertEqual(biz.name, "My Business")
    self.assertEqual(biz.owner.username, "testuser")
