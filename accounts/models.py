import random
import string
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


def generate_referral_code_helper(name):
    prefix = ''.join(c for c in (name or 'USER') if c.isalpha())[:4].upper() or 'USER'
    suffix = random.randint(1000, 9999)
    return f"{prefix}{suffix}"


class User(AbstractUser):
    ROLE_CHOICES = (
        ('client', 'Client'),
        ('freelancer', 'Freelancer'),
        ('admin', 'Admin'),
    )
    
    VERIFICATION_CHOICES = (
        ('unverified', 'Unverified'),
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    )

    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255, blank=True)
    roles = models.JSONField(default=list, blank=True)  # e.g. ['client', 'freelancer']
    profile_picture = models.TextField(blank=True, default='')  # Can store URL or base64
    bio = models.TextField(blank=True, default='')
    skills = models.JSONField(default=list, blank=True)
    portfolio = models.JSONField(default=list, blank=True)
    portfolio_items = models.JSONField(default=list, blank=True)
    rating = models.FloatField(default=0.0)
    completed_jobs = models.IntegerField(default=0)
    phone = models.CharField(max_length=50, blank=True, default='')
    education = models.JSONField(default=list, blank=True)
    languages = models.JSONField(default=list, blank=True)
    country = models.CharField(max_length=100, blank=True, default='')
    wallet_balance = models.FloatField(default=5000.0)
    
    # Ban status
    is_banned = models.BooleanField(default=False)
    banned_reason = models.TextField(blank=True, default='')
    banned_at = models.DateTimeField(null=True, blank=True)
    
    # Password Reset OTP
    reset_password_otp = models.CharField(max_length=255, null=True, blank=True)
    reset_password_expires = models.DateTimeField(null=True, blank=True)
    
    # Verification
    verification_status = models.CharField(max_length=30, choices=VERIFICATION_CHOICES, default='unverified')
    verification_document = models.CharField(max_length=500, blank=True, default='')
    is_top_rated = models.BooleanField(default=False)
    payment_verified = models.BooleanField(default=True)
    
    # Theme & Aesthetics
    theme_color = models.CharField(max_length=50, default='#3B82F6')
    header_background = models.CharField(max_length=500, blank=True, default='')
    
    # Gamification & Referral
    total_earnings = models.FloatField(default=0.0)
    referral_code = models.CharField(max_length=50, unique=True, null=True, blank=True)
    referred_by = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='referrals')
    
    # Chat blocking
    blocked_users = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='blocked_by_users')

    def save(self, *args, **kwargs):
        if not self.roles:
            self.roles = ['client', 'freelancer']
        if not self.name and (self.first_name or self.last_name):
            self.name = f"{self.first_name} {self.last_name}".strip()
        if not self.name and self.username:
            self.name = self.username
        if not self.referral_code:
            code = generate_referral_code_helper(self.name)
            while User.objects.filter(referral_code=code).exclude(pk=self.pk).exists():
                code = generate_referral_code_helper(self.name)
            self.referral_code = code
        super().save(*args, **kwargs)

    @property
    def display_name(self):
        return self.name or self.username or self.email.split('@')[0]

    @property
    def is_client(self):
        return 'client' in (self.roles or [])

    @property
    def is_freelancer(self):
        return 'freelancer' in (self.roles or [])

    @property
    def is_portal_admin(self):
        return self.is_superuser or self.is_staff or ('admin' in (self.roles or []))

    @property
    def freelancer_level_info(self):
        earnings = self.total_earnings or 0
        rating = self.rating or 0
        jobs = self.completed_jobs or 0

        levels = [
            {'level': 1, 'name': 'Starter', 'minEarnings': 0, 'minRating': 0, 'minJobs': 0, 'commission': 0.10, 'commissionPercent': 10, 'color': '#6B7280'},
            {'level': 2, 'name': 'Rising', 'minEarnings': 500, 'minRating': 3.5, 'minJobs': 5, 'commission': 0.09, 'commissionPercent': 9, 'color': '#3B82F6'},
            {'level': 3, 'name': 'Pro', 'minEarnings': 2000, 'minRating': 4.0, 'minJobs': 15, 'commission': 0.07, 'commissionPercent': 7, 'color': '#F59E0B'},
        ]

        current = levels[0]
        for lvl in levels:
            if earnings >= lvl['minEarnings'] and rating >= lvl['minRating'] and jobs >= lvl['minJobs']:
                current = lvl

        next_idx = current['level']
        next_lvl = levels[next_idx] if next_idx < len(levels) else None

        progress = 100
        if next_lvl:
            ep = min(earnings / next_lvl['minEarnings'], 1.0) if next_lvl['minEarnings'] > 0 else 1.0
            rp = min(rating / next_lvl['minRating'], 1.0) if next_lvl['minRating'] > 0 else 1.0
            jp = min(jobs / next_lvl['minJobs'], 1.0) if next_lvl['minJobs'] > 0 else 1.0
            progress = round(((ep + rp + jp) / 3.0) * 100)

        return {
            'level': current['level'],
            'name': current['name'],
            'commission': current['commission'],
            'commissionPercent': current['commissionPercent'],
            'color': current['color'],
            'next': next_lvl,
            'progress': progress,
        }

    def __str__(self):
        return f"{self.display_name} ({self.email})"
