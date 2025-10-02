from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.urls import reverse
from django.conf import settings
from .forms import CustomUserCreationForm, CSVUploadForm
from .models import CustomUser, Record
from .tasks import process_csv_file
from django.core.files.storage import default_storage
from django.utils import timezone

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # Restrict creation of admin role: only superusers can create admin role.
            if user.role == 'admin' and not (request.user.is_authenticated and request.user.is_superuser):
                user.role = 'user'
            user.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})

@login_required
def dashboard_redirect(request):
    if request.user.role == 'admin':
        return redirect('admin_dashboard')
    return redirect('user_dashboard')

def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

from django.db import models as dj_models
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_users = CustomUser.objects.filter(role='user').count()
    total_records = Record.objects.count()
    top_verifier = Record.objects.values('verifier').order_by().annotate(total=dj_models.Sum('sold_number')).order_by('-total')[:5]
    context = {
        'total_users': total_users,
        'total_records': total_records,
        'top_verifier': top_verifier,
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_users(request):
    users = CustomUser.objects.all()
    return render(request, 'admin_users.html', {'users': users})

@login_required
@user_passes_test(is_admin)
def admin_upload(request):
    result = None
    task_id = None
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            f = request.FILES['csv_file']
            # store file temporarily using default_storage
            filename = f"uploads/{timezone.now().strftime('%Y%m%d%H%M%S')}_{f.name}"
            path = default_storage.save(filename, f)
            # enqueue Celery task to process file asynchronously
            async_result = process_csv_file.delay(path)
            task_id = async_result.id
            result = {'message': 'File uploaded and processing started', 'task_id': task_id}
    else:
        form = CSVUploadForm()
    return render(request, 'admin_upload.html', {'form': form, 'result': result})

@login_required
def user_dashboard(request):
    records = request.user.records.all()
    total_sold = records.aggregate(total=dj_models.Sum('sold_number'))['total'] or 0
    return render(request, 'user_dashboard.html', {'records': records, 'total_sold': total_sold})
