from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User
from .models import Athlete
from .models import Coach
from .models import TrainingProgram
from .models import DietPlan
from .models import AthleteProgram
from .models import ProgressReport
from .models import Message
from .models import Review
from .models import Notification
from .models import Payment
from .models import Reservation
from .models import Post
admin.site.register(User, UserAdmin)

admin.site.register(Athlete)
admin.site.register(Coach)
admin.site.register(TrainingProgram)
admin.site.register(DietPlan)
admin.site.register(AthleteProgram)
admin.site.register(ProgressReport)
admin.site.register(Message)
admin.site.register(Review)
admin.site.register(Notification)
admin.site.register(Payment)
admin.site.register(Reservation)
admin.site.register(Post)
