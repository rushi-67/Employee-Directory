from django.urls import path

from . import views

urlpatterns = [
    path("", views.employee_list, name="employee_list"),
    path("employee/<int:pk>/", views.employee_detail, name="employee_detail"),
    path("employee/add/", views.employee_create, name="employee_create"),
    path("employee/<int:pk>/edit/", views.employee_update, name="employee_update"),
    path("employee/<int:pk>/delete/", views.employee_delete, name="employee_delete"),
    path("employee/<int:pk>/toggle-active/", views.employee_toggle_active, name="employee_toggle_active"),
    path("api/departments/", views.api_departments, name="api_departments"),
    path("api/employees/", views.api_employees, name="api_employees"),
    path("api/employees/<int:pk>/", views.api_employees, name="api_employee_detail"),
]