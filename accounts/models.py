from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
import random


class CustomUserManager(BaseUserManager):
    """
    Custom user manager for CustomUser model.
    Allows creating users and superusers with email as the unique identifier.
    """
    
    def create_user(self, email, password=None, **extra_fields):
        """
        Create and save a regular user with the given email and password.
        """
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and save a superuser with the given email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):

    ROLE_CHOICES = (
        ('CUSTOMER', 'Customer'),
        ('STAFF', 'Staff'),
        ('AGENT', 'Agent'),
        ('ADMIN', 'Admin'),
    )

    email = models.EmailField(unique=True)

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='CUSTOMER'
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    profile_photo = models.ImageField(
        upload_to='profile_photos/',
        blank=True,
        null=True
    )

    is_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'

    REQUIRED_FIELDS = ['first_name', 'last_name']

    objects = CustomUserManager()

    def __str__(self):
        return self.email


def generate_email_otp():
    return str(random.randint(100000, 999999))


class EmailOTP(models.Model):
    """
    Stores a one-time-password sent to a user's email
    for password reset / password change verification.
    """

    PURPOSE_CHOICES = (
        ('PASSWORD_RESET', 'Password Reset'),
        ('PASSWORD_CHANGE', 'Password Change'),
    )

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='email_otps'
    )

    otp = models.CharField(
        max_length=6,
        default=generate_email_otp
    )

    purpose = models.CharField(
        max_length=20,
        choices=PURPOSE_CHOICES,
        default='PASSWORD_RESET'
    )

    is_used = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return (timezone.now() - self.created_at).total_seconds() > 600

    def __str__(self):
        return f"{self.user.email} - {self.purpose} - {self.otp}"


class CustomerProfile(models.Model):

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE
    )

    address = models.TextField(blank=True)

    city = models.CharField(
        max_length=100,
        blank=True
    )

    pincode = models.CharField(
        max_length=10,
        blank=True
    )

    def __str__(self):
        return f"Customer - {self.user.email}"


class StaffProfile(models.Model):

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE
    )

    employee_id = models.CharField(
        max_length=20,
        unique=True
    )
    is_available = models.BooleanField(
        default=True
    )

    current_workload = models.IntegerField(
        default=0
    )

    def __str__(self):
        return f"Staff - {self.user.email}"


class DeliveryAgentProfile(models.Model):

    VEHICLE_CHOICES = (
        ('BIKE', 'Bike'),
        ('VAN', 'Van'),
        ('BICYCLE', 'Bicycle'),
    )

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE
    )

    vehicle_type = models.CharField(
        max_length=20,
        choices=VEHICLE_CHOICES,
        default='BIKE'
    )

    is_available = models.BooleanField(
        default=True
    )

    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00
    )

    def __str__(self):
        return f"Agent - {self.user.email}"

class ComplaintMessage(models.Model):
    """
    Stores messages submitted from the public
    Contact Us page. Visible on the admin dashboard
    and emailed to the relevant staff member.
    """

    STATUS_CHOICES = (
        ('OPEN', 'Open'),
        ('IN_PROGRESS', 'In Progress'),
        ('RESOLVED', 'Resolved'),
    )

    name = models.CharField(max_length=150)

    email = models.EmailField()

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    awb_number = models.CharField(
        max_length=12,
        blank=True,
        help_text="Optional - related shipment AWB number"
    )

    subject = models.CharField(
        max_length=200,
        blank=True
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='OPEN'
    )

    submitted_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='complaints'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject or 'No subject'}"
