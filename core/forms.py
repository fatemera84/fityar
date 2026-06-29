from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from .models import Athlete, Coach
from .models import Review
from .models import TrainingProgram
from .models import DietPlan
from .models import ProgressReport
from .models import Ticket
from .models import Post

User = get_user_model()

#register form 
class CustomUserCreationForm(forms.ModelForm):

    password1 = forms.CharField(
        label="رمز عبور",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control"
            }
        )
    )

    password2 = forms.CharField(
        label="تکرار رمز عبور",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control"
            }
        )
    )

    role = forms.ChoiceField(
        choices=[
            ("athlete", "ورزشکار"),
            ("coach", "مربی"),
        ],
        widget=forms.Select(
            attrs={
                "class": "form-control"
            }
        )
    )

    referral_code = forms.CharField(
        label="کد معرف",
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "اختیاری"
            }
        )
    )

    class Meta:

        model = User

        fields = [
            "username",
            "email",
            "role",
        ]

        widgets = {

            "username": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "نام کاربری"
                }
            ),

            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "ایمیل"
                }
            ),

        }

    def clean_username(self):

        username = self.cleaned_data.get("username")

        if User.objects.filter(username=username).exists():

            raise forms.ValidationError(
                "این نام کاربری قبلاً ثبت شده است."
            )

        return username

    def clean_email(self):

        email = self.cleaned_data.get("email")

        if User.objects.filter(email=email).exists():

            raise forms.ValidationError(
                "این ایمیل قبلاً ثبت شده است."
            )

        return email

    def clean_referral_code(self):

        code = self.cleaned_data.get("referral_code")

        if code:

            if not Coach.objects.filter(
                referral_code=code
            ).exists():

                raise forms.ValidationError(
                    "کد معرف معتبر نیست."
                )

        return code

    def clean_password2(self):

        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")

        if password1 != password2:

            raise forms.ValidationError(
                "رمزهای عبور مطابقت ندارند."
            )

        if len(password1) < 8:

            raise forms.ValidationError(
                "رمز عبور باید حداقل ۸ کاراکتر باشد."
            )

        if password1.isdigit():

            raise forms.ValidationError(
                "رمز عبور نباید فقط شامل عدد باشد."
            )

        return password2

    def save(self, commit=True):

        user = super().save(commit=False)

        user.set_password(
            self.cleaned_data["password1"]
        )

        role = self.cleaned_data.get("role")

        if commit:

            user.save()

            if role == "athlete":

                athlete = Athlete.objects.create(
                    user=user
                )

                referral_code = self.cleaned_data.get(
                    "referral_code"
                )

                if referral_code:

                    coach = Coach.objects.get(
                        referral_code=referral_code
                    )

                    athlete.referred_by = coach
                    athlete.save()

            elif role == "coach":

                Coach.objects.create(
                    user=user,
                    specialization="عمومی"
                )

        return user

#validations 
class VerifyEmailForm(forms.Form):

    code = forms.CharField(
        label="کد تایید",
        max_length=6,
        widget=forms.TextInput(
            attrs={
                "class": "form-control"
            }
        )
    )
# ========================
# Login Form
# ========================

class UserLoginForm(AuthenticationForm):

    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'نام کاربری'
    }))

    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'رمز عبور'
    }))


# ========================
# Athlete Profile Form
# ========================

class AthleteProfileForm(forms.ModelForm):

   class Meta:
        model = Athlete
        fields = ['gender', 'height', 'weight', 'age', 'goal']
        
        widgets = {
            'gender': forms.Select(attrs={'class': 'form-input'}),
            'goal': forms.Select(attrs={'class': 'form-input'}),
            'height': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'cm '}),
            'weight': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': ' kg'}),
            'age': forms.NumberInput(attrs={'class': 'form-input'}),
        }

def __init__(self, *args, **kwargs):
    super(AthleteProfileForm, self).__init__(*args, **kwargs)
       
    self.fields['gender'].label = "جنسیت"
    self.fields['height'].label = "قد (سانتی‌متر)"
    self.fields['weight'].label = "وزن (کیلوگرم)"
    self.fields['age'].label = "سن"
    self.fields['goal'].label = "هدف ورزشی شما"


class CoachProfileForm(forms.ModelForm):

    class Meta:
        model = Coach

        fields = [
            'gender',
            'specialization',
            'education',
            'experience_years',
            'bio'
        ]
        widgets = {
            'gender': forms.Select(attrs={'class': 'form-input'}),
            'specialization': forms.TextInput(attrs={'class': 'form-input'}),
            'education': forms.TextInput(attrs={'class': 'form-input'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-input'}),
            'bio': forms.Textarea(attrs={'class': 'form-input'}),
        }
def __init__(self, *args, **kwargs):
    super(CoachProfileForm, self).__init__(*args, **kwargs)
       
    self.fields['gender'].label = "جنسیت"
    self.fields['specialization'].label = "تخصص"
    self.fields['education'].label = "تحصیلات"
    self.fields['experience_years'].label = "تجربه کاری"
    self.fields['bio'].label = "بیو"


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review

        fields = [
            "rating",
            "comment"
        ]

        widgets = {
            "rating": forms.Select(
                attrs={"class": "form-input"}
            ),

            "comment": forms.Textarea(
                attrs={
                    "class": "form-input",
                    "rows": 4
                }
            )
        }
#trainning programm
class TrainingProgramForm(forms.ModelForm):

    class Meta:
        model = TrainingProgram

        fields = [
            "title",
            "description",
            "duration_days"
        ]       

#diet plan 
class DietPlanForm(forms.ModelForm):

    class Meta:

        model = DietPlan

        fields = [
            "title",
            "description"
        ]    

#progresss report 
class ProgressReportForm(forms.ModelForm):

    class Meta:

        model = ProgressReport

        fields = [
            "weight",
            "photo",
            "notes"
        ]        
#ticket form 
class TicketForm(forms.ModelForm):

    class Meta:

        model = Ticket

        fields = [
            "title",
            "message"
        ]

        widgets = {

            "title": forms.TextInput(
                attrs={
                    "class":"form-control",
                    "placeholder":"عنوان تیکت"
                }
            ),

            "message": forms.Textarea(
                attrs={
                    "class":"form-control",
                    "rows":6,
                    "placeholder":"مشکل خود را بنویسید..."
                }
            )

        }       
#post form 
class PostForm(forms.ModelForm):

    class Meta:

        model = Post

        fields = [
            "title",
            "category",
            "summary",
            "content",
            "image",
            "is_published"
        ]

        widgets = {

            "title": forms.TextInput(attrs={
                "class":"form-control"
            }),

            "category": forms.Select(attrs={
                "class":"form-control"
            }),

            "summary": forms.Textarea(attrs={
                "rows":3,
                "class":"form-control"
            }),

            "content": forms.Textarea(attrs={
                "rows":8,
                "class":"form-control"
            }),

            "is_published": forms.CheckboxInput()

        }        