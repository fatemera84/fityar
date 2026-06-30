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
from .models import Reservation, Coach
from .models import Review
from .forms import ReviewForm

def home(request):
    return render(request, 'home.html')


def register(request):

    if request.method == "POST":

        form = CustomUserCreationForm(request.POST)

        if form.is_valid():

            user = form.save() 

            login(request, user) 

            
            return redirect("home") 

    else:
        form = CustomUserCreationForm()

    return render(request, "register.html", {"form": form})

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

@login_required
def dashboard(request):

    context = {
        "is_athlete": request.user.is_athlete(),
        "is_coach": request.user.is_coach(),
    }

    return render(request,"dashboard_base.html",context)

@login_required
def coach_list(request):
    return render(request, "coach_list.html")


@login_required
def subscription_plans(request):
    return render(request, "subscription_plans.html")


#-------coach--------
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
from .models import Coach

@login_required
def coach_list(request):

    coaches = Coach.objects.filter(is_active=True)

    return render(
        request,
        "coach_list.html",
        {"coaches": coaches}
    )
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

@login_required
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