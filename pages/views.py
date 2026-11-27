from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


# Create your views here.
def English4Future(request):
    """Redirect authenticated users to the dashboard; otherwise render the landing page."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')


@login_required
def dashboard(request):
    return render(request, 'dashboard.html')
