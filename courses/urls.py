from django.urls import path
from . import views

urlpatterns = [
    path('', views.courses, name='courses'),
    path('<int:course_id>/', views.course_detail, name='course_detail'),

    path('<int:course_id>/units/create/', views.unit_create, name='unit_create'),
    path('units/<int:unit_id>/edit/', views.unit_edit, name='unit_edit'),
    path('units/<int:unit_id>/delete/', views.unit_delete, name='unit_delete'),

    path('units/<int:unit_id>/lessons/create/', views.lesson_create, name='lesson_create'),
    path('lessons/<int:lesson_id>/', views.lesson_detail, name='lesson_detail'),
    path('lessons/<int:lesson_id>/edit/', views.lesson_edit, name='lesson_edit'),
    path('lessons/<int:lesson_id>/delete/', views.lesson_delete, name='lesson_delete'),
    path('lessons/<int:lesson_id>/complete/', views.lesson_toggle_complete, name='lesson_toggle_complete'),

    path('lessons/<int:lesson_id>/materials/add/', views.material_add, name='material_add'),
    path('materials/<int:material_id>/delete/', views.material_delete, name='material_delete'),
]