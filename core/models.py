from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.conf import settings
import uuid
#user
class User(AbstractUser):
    referral_code = models.CharField(max_length=10, unique=True, blank=True, null=True, help_text="کد معرف کاربر")
    is_verified = models.BooleanField(default=False) 
    
    def __str__(self):
        return self.username
    
    def is_athlete(self):
        return hasattr(self, 'athlete')

    def is_coach(self):
        return hasattr(self, 'coach_profile')
#validations 
class EmailVerification(models.Model):

    user = models.ForeignKey(User,on_delete=models.CASCADE)

    code = models.CharField(max_length=6)

    created_at = models.DateTimeField( auto_now_add=True)

    def __str__(self):

        return f"{self.user.username} - {self.code}"

#Athlete
class Athlete(models.Model):
    GENDER_CHOICES = [
        ('M', 'آقا'),
        ('F', 'خانم'),
    ]

    GOAL_CHOICES = [
        ('weight_loss', 'کاهش وزن'),
        ('muscle_gain', 'عضله‌سازی'),
        ('fitness', 'آمادگی جسمانی و سلامت'),
        ('powerlifting', 'افزایش قدرت'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, verbose_name="جنسیت", null=True, blank=True)
    height = models.PositiveIntegerField(verbose_name="قد (سانتی‌متر)", null=True, blank=True)
    weight = models.PositiveIntegerField(verbose_name="وزن (کیلوگرم)", null=True, blank=True)
    age = models.PositiveIntegerField(verbose_name="سن", null=True, blank=True)
    goal = models.CharField(max_length=20, choices=GOAL_CHOICES, verbose_name="هدف ورزشی", null=True, blank=True)
    referred_by = models.ForeignKey(
    "Coach",
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="referred_athletes",
    verbose_name="معرف"
)
    def __str__(self):
        return f"پروفایل {self.user.username}"
    
    
# Coach
class Coach(models.Model):

    GENDER_CHOICES = [
        ('M', 'آقا'),
        ('F', 'خانم'),
    ]

    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='coach_profile')
    gender = models.CharField(max_length=1,choices=GENDER_CHOICES,verbose_name="جنسیت",null=True,blank=True)
    specialization = models.CharField(max_length=100,verbose_name="تخصص",blank=True)
    education = models.CharField(max_length=150,verbose_name="تحصیلات",blank=True)
    experience_years = models.PositiveIntegerField(verbose_name="تجربه کاری",null=True,blank=True)
    bio = models.TextField(blank=True)
    rating = models.DecimalField(max_digits=3,decimal_places=2,default=0)
    total_reviews = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    def __str__(self):
        return f"پروفایل {self.user.username}"
    
    def update_rating(self):

        reviews = self.reviews.all()

        if reviews.exists():

            avg = sum(
                review.rating for review in reviews
        )      / reviews.count()

            self.rating = round(avg, 1)

            self.total_reviews = reviews.count()

        else:

            self.rating = 0
            self.total_reviews = 0

        self.save()

    referral_code = models.CharField(
    max_length=12,
    unique=True,
    blank=True,
    verbose_name="کد معرف"
)

    def save(self, *args, **kwargs):

        if not self.referral_code:

            self.referral_code = str(uuid.uuid4())[:8].upper()

        super().save(*args, **kwargs)


# Training program
class TrainingProgram(models.Model):
    coach = models.ForeignKey(Coach, on_delete=models.CASCADE, related_name='programs')
    athlete = models.ForeignKey(
    Athlete,
    on_delete=models.CASCADE,
    related_name="training_programs",
    null=True,
    blank=True
)
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration_days = models.IntegerField(help_text="تعداد روزهای برنامه")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

# Diet plan
class DietPlan(models.Model):

    coach = models.ForeignKey(Coach, on_delete=models.CASCADE)
    athlete = models.ForeignKey(Athlete,on_delete=models.CASCADE,related_name="Diet_plan",null=True,blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    def __str__(self):
        return self.title

# مدل ارتباطی بین ورزشکار و برنامه (برای رزرو و دریافت)
class AthleteProgram(models.Model):
    athlete = models.ForeignKey(Athlete, on_delete=models.CASCADE)
    program = models.ForeignKey(TrainingProgram, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'در انتظار'),
        ('active', 'فعال'),
        ('completed', 'تکمیل شده'),
        ('cancelled', 'لغو شده')
    ], default='pending')
    assigned_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('athlete', 'program')

# progress report
class ProgressReport(models.Model):

    athlete = models.ForeignKey(Athlete,on_delete=models.CASCADE)
    weight = models.DecimalField( max_digits=5,decimal_places=2,null=True,blank=True)
    photo = models.ImageField(upload_to="progress_photos/", null=True,blank=True)
    notes = models.TextField( blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"گزارش {self.athlete.user.username}"
    
# message
class Message(models.Model):

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_messages"
    )

    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_messages"
    )

    text = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.sender} -> {self.receiver}"

# rating
class Review(models.Model):
    athlete = models.ForeignKey(Athlete, on_delete=models.CASCADE)
    coach = models.ForeignKey(Coach, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], help_text="امتیاز از 1 تا 5")
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"نظر {self.athlete.user.username} برای {self.coach.user.username}"
    coach = models.ForeignKey(
    Coach,
    on_delete=models.CASCADE,
    related_name="reviews"
)
# notification
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message

#paymant 
class Payment(models.Model):
    athlete = models.ForeignKey(Athlete,on_delete=models.CASCADE)

    coach = models.ForeignKey(Coach,on_delete=models.CASCADE)

    amount = models.IntegerField()

    status = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

#reservation
from django.utils import timezone
from datetime import timedelta

class Reservation(models.Model):
    status = models.CharField(
    max_length=20,
    choices=[
        ("pending", "در انتظار پرداخت"),
        ("active", "فعال"),
        ("expired", "منقضی شده"),
        ("cancelled", "لغو شده"),
    ],
    default="pending"
)
    athlete = models.ForeignKey(
        Athlete,
        on_delete=models.CASCADE
    )

    coach = models.ForeignKey(
        Coach,
        on_delete=models.CASCADE
    )

    price = models.PositiveIntegerField(
        default=50000
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    expires_at = models.DateTimeField()

    is_paid = models.BooleanField(
        default=False
    )

    def save(self, *args, **kwargs):

        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=24)

        super().save(*args, **kwargs)
        
#coach and athlete
class CoachAthlete(models.Model):
    coach = models.ForeignKey(
        Coach,
        on_delete=models.CASCADE,
        related_name='athletes'
    )

    athlete = models.OneToOneField(
        Athlete,
        on_delete=models.CASCADE,
        related_name='coach_relation'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)

#ticket 
class Ticket(models.Model):

    STATUS_CHOICES = [
        ("open", "در انتظار پاسخ"),
        ("answered", "پاسخ داده شده"),
        ("closed", "بسته شده"),
    ]

    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="tickets")
    title = models.CharField(max_length=150)
    message = models.TextField()
    answer = models.TextField(blank=True,null=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.title
    
#post
class Post(models.Model):

    CATEGORY_CHOICES = [
        ("article", "مقاله"),
        ("news", "خبر"),
        ("offer", "تخفیف"),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20,choices=CATEGORY_CHOICES,default="article")
    summary = models.CharField(max_length=300)
    content = models.TextField()
    image = models.ImageField(upload_to="posts/")
    author = models.ForeignKey(User,on_delete=models.CASCADE)
    is_published = models.BooleanField( default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title   