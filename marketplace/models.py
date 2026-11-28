from django.db import models
from django.conf import settings
from django.utils import timezone


class Service(models.Model):
    CATEGORY_CHOICES = (
        ('Programming & Tech', 'Programming & Tech'),
        ('Graphics & Design', 'Graphics & Design'),
        ('Video & Animation', 'Video & Animation'),
        ('Writing & Translation', 'Writing & Translation'),
        ('Music & Audio', 'Music & Audio'),
        ('Other', 'Other'),
    )

    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.FloatField()
    currency = models.CharField(max_length=10, default='USD')
    delivery_time = models.CharField(max_length=50)  # e.g. "3 Days"
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    tags = models.JSONField(default=list, blank=True)
    image = models.TextField(blank=True, default='')  # Can store image URL or path
    freelancer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='services')
    rating = models.FloatField(default=0.0)
    reviews_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def update_rating(self):
        revs = self.reviews.all()
        if revs.exists():
            avg = sum(r.rating for r in revs) / revs.count()
            self.rating = round(avg, 1)
            self.reviews_count = revs.count()
        else:
            self.rating = 0.0
            self.reviews_count = 0
        self.save()


class ServiceAddon(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='addons')
    title = models.CharField(max_length=255)
    price = models.FloatField()
    description = models.TextField(blank=True, default='')

    def __str__(self):
        return f"{self.title} (+${self.price})"


class Job(models.Model):
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('closed', 'Closed'),
        ('in_progress', 'In Progress'),
    )

    title = models.CharField(max_length=255)
    description = models.TextField()
    budget = models.FloatField()
    currency = models.CharField(max_length=10, default='USD')
    delivery_time = models.CharField(max_length=50)
    category = models.CharField(max_length=100)
    skills = models.JSONField(default=list, blank=True)
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='jobs')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def proposals_count(self):
        return self.proposals.count()


class Proposal(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('withdrawn', 'Withdrawn'),
    )

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='proposals')
    freelancer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='proposals')
    title = models.CharField(max_length=255)
    description = models.TextField()
    bid_amount = models.FloatField()
    delivery_time = models.CharField(max_length=50)
    cover_letter = models.TextField(blank=True, default='')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('job', 'freelancer')

    def __str__(self):
        return f"Proposal for {self.job.title} by {self.freelancer.display_name}"


class Review(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='reviews')
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_given')
    client_name = models.CharField(max_length=255)
    rating = models.IntegerField(default=5)  # 1 to 5
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.client_name and self.client:
            self.client_name = self.client.display_name
        super().save(*args, **kwargs)
        self.service.update_rating()

    def __str__(self):
        return f"{self.rating}* by {self.client_name} on {self.service.title}"


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('delivered', 'Delivered'),
        ('completed', 'Completed'),
        ('disputed', 'Disputed'),
        ('cancelled', 'Cancelled'),
    )

    DISPUTE_CATEGORIES = (
        ('quality_issue', 'Quality Issue'),
        ('not_as_described', 'Not As Described'),
        ('late_delivery', 'Late Delivery'),
        ('plagiarism', 'Plagiarism'),
        ('fraud', 'Fraud'),
        ('other', 'Other'),
    )

    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='client_orders')
    freelancer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='freelancer_orders')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='orders')
    price = models.FloatField()
    currency = models.CharField(max_length=10, default='USD')
    escrow_amount = models.FloatField(default=0.0)
    selected_addons = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='in_progress')
    delivery_time = models.CharField(max_length=50, blank=True, default='')
    referral_credited = models.BooleanField(default=False)
    deadline = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    dispute_window_ends_at = models.DateTimeField(null=True, blank=True)
    revision_count = models.IntegerField(default=0)
    
    # Dispute fields
    dispute_category = models.CharField(max_length=50, choices=DISPUTE_CATEGORIES, blank=True, default='')
    dispute_reason = models.TextField(blank=True, default='')
    dispute_opened_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='disputes_opened')
    dispute_opened_at = models.DateTimeField(null=True, blank=True)
    dispute_resolution = models.JSONField(default=dict, blank=True)
    dispute_timeline = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.id} - {self.service.title}"

    @property
    def latest_delivery(self):
        return self.deliveries.order_by('-created_at').first()


class Delivery(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='deliveries')
    file = models.TextField(blank=True, default='')  # File path or link
    message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Delivery for Order #{self.order.id}"


class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=50, default='system')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    link = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification to {self.recipient.display_name}: {self.message[:40]}"


class SavedService(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_services_rel')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='saved_by_rel')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'service')


class SavedJob(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_jobs_rel')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='saved_by_rel')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'job')
