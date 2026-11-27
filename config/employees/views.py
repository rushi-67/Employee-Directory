import json

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt

from .forms import EmployeeForm
from .models import Department, Employee


def employee_list(request):
    query = request.GET.get("q", "").strip()
    department = request.GET.get("department", "").strip()
    status = request.GET.get("status", "").strip()
    employees = Employee.objects.select_related("department").all()
    if query:
        employees = employees.filter(
            Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )
    if department.isdigit():
        employees = employees.filter(department_id=department)
    if status == "active":
        employees = employees.filter(is_active=True)
    elif status == "inactive":
        employees = employees.filter(is_active=False)

    paginator = Paginator(employees.order_by("last_name", "first_name"), 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "employees/employee_list.html", {
        "page_obj": page_obj,
        "departments": Department.objects.all(),
        "query": query,
        "selected_department": department,
        "selected_status": status,
    })


def employee_detail(request, pk):
    employee = get_object_or_404(Employee.objects.select_related("department"), pk=pk)
    return render(request, "employees/employee_detail.html", {"employee": employee})


def employee_create(request):
    form = EmployeeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        employee = form.save()
        messages.success(request, f"{employee.full_name} was added successfully.")
        return redirect("employee_detail", pk=employee.pk)
    return render(request, "employees/employee_form.html", {"form": form, "title": "Add employee"})


def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    form = EmployeeForm(request.POST or None, instance=employee)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Employee details were updated.")
        return redirect("employee_detail", pk=employee.pk)
    return render(request, "employees/employee_form.html", {"form": form, "title": "Edit employee"})


def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        name = employee.full_name
        employee.delete()
        messages.success(request, f"{name} was deleted.")
        return redirect("employee_list")
    return render(request, "employees/employee_confirm_delete.html", {"employee": employee})


def employee_toggle_active(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        employee.is_active = not employee.is_active
        employee.save(update_fields=["is_active"])
        messages.success(request, "Employee status was updated.")
    return redirect("employee_detail", pk=employee.pk)


def _employee_json(employee):
    return {
        "id": employee.pk,
        "first_name": employee.first_name,
        "last_name": employee.last_name,
        "full_name": employee.full_name,
        "email": employee.email,
        "phone": employee.phone,
        "role": employee.role,
        "salary": str(employee.salary),
        "department": {"code": employee.department.code, "name": employee.department.name},
        "joining_date": employee.joining_date.isoformat(),
        "is_active": employee.is_active,
    }


def api_departments(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed"}, status=405)
    return JsonResponse({"results": [
        {"id": d.pk, "code": d.code, "name": d.name}
        for d in Department.objects.all()
    ]})


@csrf_exempt
def api_employees(request, pk=None):
    if request.method == "GET":
        if pk is not None:
            try:
                employee = Employee.objects.select_related("department").get(pk=pk)
            except Employee.DoesNotExist:
                return JsonResponse({"error": "Employee not found"}, status=404)
            return JsonResponse(_employee_json(employee))

        employees = Employee.objects.select_related("department").all()
        query = request.GET.get("q", "").strip()
        department = request.GET.get("department", "").strip()
        status = request.GET.get("status", "").strip()
        if query:
            employees = employees.filter(
                Q(first_name__icontains=query) | Q(last_name__icontains=query)
                | Q(email__icontains=query)
            )
        if department:
            employees = employees.filter(department__code__iexact=department)
        if status in ("active", "inactive"):
            employees = employees.filter(is_active=(status == "active"))
        paginator = Paginator(employees.order_by("last_name", "first_name"), 10)
        page = paginator.get_page(request.GET.get("page", 1))
        return JsonResponse({
            "count": paginator.count,
            "page": page.number,
            "pages": paginator.num_pages,
            "results": [_employee_json(employee) for employee in page.object_list],
        })

    if request.method not in ("POST", "PUT", "PATCH", "DELETE"):
        return JsonResponse({"error": "Method not allowed"}, status=405)
    if pk is None and request.method != "POST":
        return JsonResponse({"error": "An employee ID is required for this method"}, status=400)
    if pk is not None and request.method == "POST":
        return JsonResponse({"error": "Use PUT or PATCH to update an employee"}, status=405)

    if pk is not None:
        try:
            employee = Employee.objects.get(pk=pk)
        except Employee.DoesNotExist:
            return JsonResponse({"error": "Employee not found"}, status=404)
    else:
        employee = None
    if request.method == "DELETE":
        employee.delete()
        return JsonResponse({"message": "Employee deleted"}, status=200)

    try:
        payload = json.loads(request.body or "{}")
        if not isinstance(payload, dict):
            raise ValueError("JSON body must be an object")
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
        return JsonResponse({"error": f"Invalid JSON: {exc}"}, status=400)

    data = payload
    if request.method == "PATCH":
        data = {
            "first_name": employee.first_name,
            "last_name": employee.last_name,
            "email": employee.email,
            "phone": employee.phone,
            "role": employee.role,
            "department": employee.department_id,
            "joining_date": employee.joining_date.isoformat(),
            "salary": employee.salary,
            "is_active": employee.is_active,
            **payload,
        }
    elif request.method == "PUT":
        required = {"first_name", "last_name", "email", "role", "department", "joining_date", "salary"}
        missing = sorted(required - payload.keys())
        if missing:
            return JsonResponse({"error": "Missing required fields", "fields": missing}, status=400)

    form = EmployeeForm(data, instance=employee)
    if not form.is_valid():
        return JsonResponse({"error": "Validation failed", "fields": form.errors.get_json_data()}, status=400)

    saved = form.save()
    return JsonResponse(_employee_json(saved), status=201 if employee is None else 200)