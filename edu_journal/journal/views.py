from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import redirect, render
from .forms import AttendanceForm, RegisterForm
from .models import Student, Attendance


def index(request):
    return render(
        request,
        'journal/index.html',
        {'welcome': 'Добро пожаловать в систему!'},
    )


def about(request):
    return render(request, 'journal/about.html')


def contacts(request):
    return render(request, 'journal/contacts.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            group = form.cleaned_data.get('group')
            if group:
                Student.objects.create(
                    name=user.get_full_name() or user.username,
                    group=group,
                    user_profile=user,
                )
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'journal/register.html', {'form': form})


def is_teacher(user):
    return user.is_authenticated and user.is_staff


@login_required
@user_passes_test(is_teacher)
def add_attendance(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('attendance_list')
    else:
        form = AttendanceForm()

    return render(
        request,
        'journal/add_attendance.html',
        {'form': form},
    )

@login_required(login_url='login')
def attendance_list(request):
    records = Attendance.objects.select_related('student', 'student__group').order_by('-date')
    return render(
        request,
        'journal/attendance_list.html',
        {'records': records},
    )

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm(request)

    return render(request, 'journal/login.html', {'form': form})

def logout_view(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')
