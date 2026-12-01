from django.urls import path
from . import views

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('manage/', views.manage_tasks, name='manage_tasks'),
    path('delete/<int:task_id>/', views.delete_task, name='delete_task'),
    path('complete/student/<int:task_id>/',
         views.complete_by_student, name='complete_by_student'),
    path('submission/edit/<int:task_id>/', views.edit_submission, name='edit_submission'),
    path('edit/<int:task_id>/', views.edit_task, name='edit_task'),
    path('review/<int:task_id>/', views.review_task, name='review_task')
    ]

"""Route Prefix: The initial segment in the URL that identifies and routes the request to the corresponding view"""