from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth import logout
from .forms import CustomUserCreationForm
from .forms import UserLoginForm
from .models import Athlete
from .forms import AthleteProfileForm
from django.contrib.auth.decorators import login_required
from .forms import CoachProfileForm
from .models import Reservation
from django.shortcuts import get_object_or_404
from .models import Coach
from .models import Reservation, Coach
from .models import Review
from .forms import ReviewForm
from .forms import TrainingProgramForm
from .models import TrainingProgram
from .forms import DietPlanForm
from .models import DietPlan
from django.db.models import Q
from .models import Message
from .models import User
from .forms import ProgressReportForm
from .models import ProgressReport
from .models import Notification
import random
from django.core.mail import send_mail
from .models import EmailVerification
from .forms import VerifyEmailForm
from .forms import TicketForm
from .models import Ticket
from .models import Post
from .forms import PostForm

def home(request):

    posts = Post.objects.filter(
        is_published=True
    ).order_by(
        "-created_at"
    )[:3]

    return render(
        request,
        "home.html",
        {
            "posts": posts
        }
    )

#register
def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.save()
            role = form.cleaned_data.get("role")
            if role == "athlete":
                Athlete.objects.create(user=user)
            elif role == "coach":
                Coach.objects.create(user=user,specialization="عمومی")
            code = str(random.randint(100000,999999))
            
            #email validation
            EmailVerification.objects.create(user=user,code=code)

            send_mail(
                "کد تایید حساب",
                f"کد تایید شما: {code}",
                None,
                [user.email],
                fail_silently=False
            )
            request.session[
                "verify_user_id"
            ] = user.id

            return redirect(
                "verify_email"
            )
    else:

        form = CustomUserCreationForm()

    return render(
        request,
        "register.html",
        {
            "form": form
        }
    )
#validation 
def verify_email(request):

    user_id = request.session.get(
        "verify_user_id"
    )

    if not user_id:

        return redirect(
            "register"
        )

    user = User.objects.get(
        id=user_id
    )

    if request.method == "POST":

        form = VerifyEmailForm(
            request.POST
        )

        if form.is_valid():

            code = form.cleaned_data[
                "code"
            ]

            verification = EmailVerification.objects.filter(
                user=user,
                code=code
            ).first()

            if verification:

                user.is_active = True

                user.is_verified = True

                user.save()

                verification.delete()

                login(
                    request,
                    user
                )

                return redirect(
                    "home"
                )

            else:

                form.add_error(
                    "code",
                    "کد وارد شده صحیح نیست"
                )

    else:

        form = VerifyEmailForm()

    return render(
        request,
        "verify_email.html",
        {
            "form": form
        }
    )

#login form
def user_login(request):

    if request.method == "POST":

        form = UserLoginForm(request, data=request.POST)

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            return redirect("home")

    else:
        form = UserLoginForm(request)

    return render(request, "login.html", {"form": form})

#logout form
def user_logout(request):
    logout(request)
    return redirect("home")

#athlete_profile_edit
@login_required
def athlete_profile_edit(request):

    if not request.user.is_athlete():
        return redirect("home")

    athlete = request.user.athlete

    if request.method == "POST":

        form = AthleteProfileForm(
            request.POST,
            instance=athlete
        )

        if form.is_valid():
            form.save()
            return redirect("dashboard")

    else:

        form = AthleteProfileForm(
            instance=athlete
        )

    context = {
        "form": form,
        "is_athlete": request.user.is_athlete(),
        "is_coach": request.user.is_coach(),
    }

    return render(
        request,
        "athlete_profile_edit.html",
        context
    )

#dashboard
@login_required
def dashboard(request):

    is_athlete = request.user.is_athlete()
    is_coach = request.user.is_coach()

    context = {
        "is_athlete": is_athlete,
        "is_coach": is_coach,
    }

    if is_coach:

        coach = request.user.coach_profile

        context["referral_code"] = coach.referral_code

        context["referred_count"] = coach.referred_athletes.count()

        context["referred_users"] = coach.referred_athletes.all()

    return render(request,"dashboard_base.html",context)

#coach list
@login_required
def coach_list(request):
    return render(request, "coach_list.html")


@login_required
def subscription_plans(request):
    return render(request, "subscription_plans.html")


#coach
@login_required
def coach_profile_edit(request):

    if not request.user.is_coach():
        return redirect("home")

    coach = request.user.coach_profile

    if request.method == "POST":

        form = CoachProfileForm(
            request.POST,
            instance=coach
        )

        if form.is_valid():
            form.save()
            return redirect("dashboard")

    else:

        form = CoachProfileForm(
            instance=coach
        )

    return render(
        request,
        "coach_profile_edit.html",
        {
            "form": form,
            "is_athlete": request.user.is_athlete(),
            "is_coach": request.user.is_coach(),
        }
    )

#coach_list
def coach_list(request):
    coaches = Coach.objects.filter(is_active=True)
    return render(request,"coach_list.html",{"coaches": coaches})

#reservations
@login_required
def reserve_coach(request, coach_id):

    if not request.user.is_athlete():
        return redirect("home")

    coach = get_object_or_404(
        Coach,
        id=coach_id
    )

    existing_reservation = Reservation.objects.filter(
        athlete=request.user.athlete,
        status__in=["pending", "active"]
    ).first()

    if existing_reservation:
        return redirect("my_reservations")

    Reservation.objects.create(
        athlete=request.user.athlete,
        coach=coach
    )

    return redirect("my_reservations")

#coach deatail
def coach_detail(request, coach_id):

    coach = get_object_or_404(
        Coach,
        id=coach_id
    )
    reviews = Review.objects.filter(
        coach=coach
    ).order_by("-created_at")

    return render(
    request,
    "coach_detail.html",
    {
        "coach": coach,
        "reviews": reviews,
    }
)

#reservation
@login_required
def my_reservations(request):

    if not request.user.is_athlete():
        return redirect("home")

    reservations = Reservation.objects.filter(
        athlete=request.user.athlete
    ).order_by("-created_at")

    return render(
        request,
        "my_reservations.html",
        {
            "reservations": reservations
        }
    )

#pardakht
@login_required
def pay_reservation(request, reservation_id):

    reservation = get_object_or_404(
        Reservation,
        id=reservation_id
    )

    if reservation.athlete.user != request.user:
        return redirect("home")

    reservation.is_paid = True
    reservation.status = "active"
    reservation.save()

    return redirect("my_reservations")

@login_required
def add_review(request, coach_id):

    if not request.user.is_athlete():
        return redirect("home")

    coach = get_object_or_404(
        Coach,
        id=coach_id
    )

    athlete = request.user.athlete

    existing_review = Review.objects.filter(
        athlete=athlete,
        coach=coach
    ).first()

    if existing_review:
        return redirect(
            "coach_detail",
            coach_id=coach.id
        )

    if request.method == "POST":

        form = ReviewForm(request.POST)

        if form.is_valid():

            review = form.save(commit=False)

            review.athlete = athlete
            review.coach = coach

            review.save()

            coach.update_rating()

            return redirect(
                "coach_detail",
                coach_id=coach.id
            )

    else:

        form = ReviewForm()

    return render(
        request,
        "add_review.html",
        {
            "form": form,
            "coach": coach
        }
    )

#view athletes
@login_required
def my_athletes(request):

    if not request.user.is_coach():
        return redirect("home")

    reservations = Reservation.objects.filter(
        coach=request.user.coach_profile,
        status = "active"
    )

    athletes = Athlete.objects.filter(
        id__in=reservations.values_list(
            "athlete_id",
            flat=True
        )
    )

    return render(
        request,
        "my_athletes.html",
        {
            "athletes": athletes
        }
    )

#athlete detail (coach see)
@login_required
def athlete_detail(request, athlete_id):

    if not request.user.is_coach():
        return redirect("home")

    athlete = get_object_or_404(
        Athlete,
        id=athlete_id
    )

    training_programs = TrainingProgram.objects.filter(
        athlete=athlete
    ).order_by("-created_at")

    diet_plans = DietPlan.objects.filter(
        athlete=athlete
    ).order_by("-created_at")

    progress_reports = ProgressReport.objects.filter(
        athlete=athlete
    ).order_by("-created_at")

    return render(
    request,
    "athlete_detail.html",
    {
        "athlete": athlete,
        "training_programs": training_programs,
        "diet_plans": diet_plans,
        "progress_reports": progress_reports,
    }
)

#training program
@login_required
def create_training_program(
    request,
    athlete_id
):

    if not request.user.is_coach():
        return redirect("home")

    athlete = get_object_or_404(
        Athlete,
        id=athlete_id
    )

    if request.method == "POST":

        form = TrainingProgramForm(
            request.POST
        )

        if form.is_valid():

            program = form.save(
                commit=False
            )

            program.coach = (
                request.user.coach_profile
            )

            program.athlete = athlete

            program.save()

            Notification.objects.create(
                user=athlete.user,
                message="مربی شما یک برنامه تمرینی جدید ثبت کرد."
            )

            return redirect(
                "athlete_detail",
            athlete_id=athlete.id
            )
    else:

        form = TrainingProgramForm()

    return render(
        request,
        "create_training_program.html",
        {
            "form": form,
            "athlete": athlete
        }
    )

#show training program
@login_required
def my_training_programs(request):

    if not request.user.is_athlete():
        return redirect("home")

    programs = TrainingProgram.objects.filter(
        athlete=request.user.athlete
    ).order_by("-created_at")

    return render(
        request,
        "my_training_programs.html",
        {
            "programs": programs
        }
    )

#Diet plan
@login_required
def create_diet_plan(request, athlete_id):

    if not request.user.is_coach():
        return redirect("home")

    athlete = get_object_or_404(
        Athlete,
        id=athlete_id
    )

    if request.method == "POST":

        form = DietPlanForm(
            request.POST
        )

        if form.is_valid():

            diet = form.save(
                commit=False
            )

            diet.coach = request.user.coach_profile
            diet.athlete = athlete

            diet.save()

            Notification.objects.create(
                user=athlete.user,
                message="مربی شما یک برنامه غذایی جدید ثبت کرد."
            )

            return redirect(
                "athlete_detail",
                athlete_id=athlete.id
            )            
    else:

        form = DietPlanForm()

    return render(
        request,
        "create_diet_plan.html",
        {
            "form": form,
            "athlete": athlete
        }
    )

#show diet plan
@login_required
def my_diet_plans(request):

    if not request.user.is_athlete():
        return redirect("home")

    diets = DietPlan.objects.filter(
        athlete=request.user.athlete
    ).order_by("-created_at")

    return render(
        request,
        "my_diet_plans.html",
        {
            "diets": diets
        }
    )

#my coach 
@login_required
def my_coach(request):

    if not request.user.is_athlete():
        return redirect("home")

    reservation = Reservation.objects.filter(
        athlete=request.user.athlete,
        status="active"
    ).order_by("-created_at").first()

    return render(
        request,
        "my_coach.html",
        {
            "reservation": reservation
        }
    )

#message
from django.db.models import Q

@login_required
def chat_view(request, user_id):

    other_user = get_object_or_404(
        User,
        id=user_id
    )

    messages = Message.objects.filter(
        Q(
            sender=request.user,
            receiver=other_user
        ) |
        Q(
            sender=other_user,
            receiver=request.user
        )
    ).order_by("created_at")

    if request.method == "POST":

        text = request.POST.get("text")

        if text:

            Message.objects.create(
                sender=request.user,
                receiver=other_user,
                text=text
            )

            Notification.objects.create(
                user=other_user,
                message=f"{request.user.username} برای شما پیام جدید ارسال کرد."
            )

            return redirect(
                "chat",
                user_id=other_user.id
            )

    return render(
        request,
        "chat.html",
        {
            "messages": messages,
            "other_user": other_user
        }
    )

#notifications
@login_required
def notifications(request):

    notifications = Notification.objects.filter(
        user=request.user
    ).order_by("-created_at")

    notifications.filter(
        is_read=False
    ).update(
        is_read=True
    )

    return render(
        request,
        "notifications.html",
        {
            "notifications": notifications
        }
    )

#notification mark 
@login_required
def mark_notification_read(
    request,
    notification_id
):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )

    notification.is_read = True
    notification.save()

    return redirect(request.META.get("HTTP_REFERER", "home"))

#athlete progress report
@login_required
def my_progress_reports(request):

    if not request.user.is_athlete():
        return redirect("home")

    if request.method == "POST":

        form = ProgressReportForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            report = form.save(
                commit=False
            )

            report.athlete = request.user.athlete

            report.save()

            active_reservation = Reservation.objects.filter(
                athlete=request.user.athlete,
                status="active"
            ).first()

            if active_reservation:

                Notification.objects.create(
                    user=active_reservation.coach.user,
                    message=f"{request.user.username} گزارش پیشرفت جدید ثبت کرد."
                )

            return redirect(
                "my_progress_reports"
            )

    else:

        form = ProgressReportForm()

    reports = ProgressReport.objects.filter(
        athlete=request.user.athlete
    ).order_by("-created_at")

    return render(
        request,
        "athlete_progress_report.html",
        {
            "form": form,
            "reports": reports
        }
    )
#delete training programm
@login_required
def delete_training_program(request, program_id):

    program = get_object_or_404(
        TrainingProgram,
        id=program_id
    )

    athlete_id = program.athlete.id

    program.delete()

    return redirect(
        "athlete_detail",
        athlete_id=athlete_id
    )

#edit training programm
@login_required
def edit_training_program(
    request,
    program_id
):

    program = get_object_or_404(
        TrainingProgram,
        id=program_id
    )

    if request.method == "POST":

        form = TrainingProgramForm(
            request.POST,
            instance=program
        )

        if form.is_valid():

            form.save()

            Notification.objects.create(
                user=program.athlete.user,
                message="برنامه تمرینی شما بروزرسانی شد."
            )

            return redirect(
                "athlete_detail",
                athlete_id=program.athlete.id
            )

    else:

        form = TrainingProgramForm(
            instance=program
        )

    return render(
        request,
        "edit_training_program.html",
        {
            "form": form
        }
    )

#delete diet plan
@login_required
def delete_diet_plan(request, plan_id):

    plan = get_object_or_404(
        DietPlan,
        id=plan_id
    )

    athlete_id = plan.athlete.id

    plan.delete()

    return redirect(
        "athlete_detail",
        athlete_id=athlete_id
    )

#editing diet plan
@login_required
def edit_diet_plan(
    request,
    plan_id
):

    plan = get_object_or_404(
        DietPlan,
        id=plan_id
    )

    if request.method == "POST":

        form = DietPlanForm(
            request.POST,
            instance=plan
        )

        if form.is_valid():

            form.save()
            
            Notification.objects.create(
                user=plan.athlete.user,
                message="برنامه غذایی شما بروزرسانی شد."
            )

            return redirect(
                "athlete_detail",
                athlete_id=plan.athlete.id
            )

    else:

        form = DietPlanForm(
            instance=plan
        )

    return render(
        request,
        "edit_diet_plan.html",
        {
            "form": form
        }
    )
# Ticket
@login_required
def my_tickets(request):

    if request.method == "POST":

        form = TicketForm(request.POST)

        if form.is_valid():

            ticket = form.save(commit=False)

            ticket.user = request.user

            ticket.save()

            Notification.objects.create(
                user=request.user,
                message="تیکت شما با موفقیت ثبت شد."
            )

            return redirect("my_tickets")

    else:

        form = TicketForm()

    tickets = Ticket.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "my_tickets.html",
        {
            "form": form,
            "tickets": tickets
        }
    )

# Manage Tickets
@login_required
def manage_tickets(request):

    if not request.user.is_staff:
        return redirect("home")

    if request.method == "POST":

        ticket = get_object_or_404(
            Ticket,
            id=request.POST.get("ticket_id")
        )

        answer = request.POST.get("answer")

        if answer:

            ticket.answer = answer
            ticket.status = "answered"
            ticket.save()

            Notification.objects.create(
                user=ticket.user,
                message="پشتیبانی به تیکت شما پاسخ داد."
            )

        return redirect("manage_tickets")

    tickets = Ticket.objects.all().order_by("-created_at")

    return render(
        request,
        "manage_tickets.html",
        {
            "tickets": tickets
        }
    )

#creat post 
@login_required
def create_post(request):

    if not request.user.is_staff:
        return redirect("home")

    if request.method == "POST":

        form = PostForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            post = form.save(
                commit=False
            )

            post.author = request.user

            post.save()

            return redirect(
                "manage_posts"
            )

    else:

        form = PostForm()

    return render(
        request,
        "create_post.html",
        {
            "form": form
        }
    )

#manage post 
@login_required
def manage_posts(request):

    if not request.user.is_staff:
        return redirect("home")

    posts = Post.objects.all().order_by(
        "-created_at"
    )

    return render(
        request,
        "manage_posts.html",
        {
            "posts":posts
        }
    )

#delete post 
@login_required
def delete_post(request, post_id):

    if not request.user.is_staff:
        return redirect("home")

    post = get_object_or_404(
        Post,
        id=post_id
    )

    post.delete()

    return redirect("manage_posts")

#edit post 
@login_required
def edit_post(request, post_id):

    if not request.user.is_staff:
        return redirect("home")

    post = get_object_or_404(
        Post,
        id=post_id
    )

    if request.method == "POST":

        form = PostForm(
            request.POST,
            request.FILES,
            instance=post
        )

        if form.is_valid():

            form.save()

            return redirect(
                "manage_posts"
            )

    else:

        form = PostForm(
            instance=post
        )

    return render(
        request,
        "create_post.html",
        {
            "form": form
        }
    )

def post_detail(request, post_id):

    post = get_object_or_404(Post,id=post_id,is_published=True)
    return render(request,"post_detail.html",{"post": post})

#about us 
def about(request):

    return render(request,"aboutus.html")