"""
URL configuration for english4future project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from pages import views as pages_views
from users import views as user_views
from task import views as task_views
from courses import views as courses_views
from django.urls import include
from teacher import views as teacher_views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', pages_views.English4Future, name='English4Future'),
    path('signup/', user_views.user_signup, name='signup'),
    path('signin/', user_views.user_signin, name='signin'),
    path('task/', include('task.urls')),
    path('courses/', courses_views.courses, name='courses'),
    path('courses/<int:course_id>/', courses_views.course_detail, name='course_detail'),
    path('courses/<int:course_id>/units/create/', courses_views.unit_create, name='unit_create'),
    path('courses/units/<int:unit_id>/edit/', courses_views.unit_edit, name='unit_edit'),
    path('courses/units/<int:unit_id>/delete/', courses_views.unit_delete, name='unit_delete'),
    path('courses/units/<int:unit_id>/lessons/create/', courses_views.lesson_create, name='lesson_create'),
    path('courses/lessons/<int:lesson_id>/edit/', courses_views.lesson_edit, name='lesson_edit'),
    path('courses/lessons/<int:lesson_id>/delete/', courses_views.lesson_delete, name='lesson_delete'),
    path('dashboard/', pages_views.dashboard, name='dashboard'),
    path('logout/', user_views.signout, name='logout'),
    path('teacher/', include('teacher.urls')),
 
]

admin.site.site_header = "English4Future Admin"
admin.site.site_title = "English4Future Panel"
admin.site.index_title = "Bienvenido al Panel de Control"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)