from datetime import date

from django.db import migrations, models
import django.db.models.deletion


DEPARTMENTS = [
    ("ENG", "Engineering"),
    ("HR", "Human Resources"),
    ("FIN", "Finance"),
    ("OPS", "Operations"),
    ("MKT", "Marketing"),
]


def move_existing_data(apps, schema_editor):
    Department = apps.get_model("employees", "Department")
    Employee = apps.get_model("employees", "Employee")
    departments = {
        code: Department.objects.create(code=code, name=name)
        for code, name in DEPARTMENTS
    }
    for employee in Employee.objects.all().iterator():
        employee.department_new_id = departments.get(
            employee.department, departments["ENG"]
        ).pk
        employee.joining_date = date.today()
        employee.is_active = True
        employee.save(update_fields=["department_new", "joining_date", "is_active"])


def restore_department_codes(apps, schema_editor):
    Employee = apps.get_model("employees", "Employee")
    for employee in Employee.objects.select_related("department_new").iterator():
        employee.department = employee.department_new.code
        employee.save(update_fields=["department"])


class Migration(migrations.Migration):
    dependencies = [("employees", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="Department",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=3, unique=True)),
                ("name", models.CharField(max_length=100, unique=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.AddField(
            model_name="employee",
            name="department_new",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="employees", to="employees.department"),
        ),
        migrations.AddField(
            model_name="employee",
            name="joining_date",
            field=models.DateField(null=True),
        ),
        migrations.AddField(
            model_name="employee",
            name="is_active",
            field=models.BooleanField(default=True),
        ),
        migrations.RunPython(move_existing_data, restore_department_codes),
        migrations.RemoveField(model_name="employee", name="department"),
        migrations.RenameField(model_name="employee", old_name="department_new", new_name="department"),
        migrations.AlterField(
            model_name="employee",
            name="department",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="employees", to="employees.department"),
        ),
        migrations.AlterField(model_name="employee", name="joining_date", field=models.DateField()),
        migrations.AlterModelOptions(
            name="employee",
            options={"ordering": ["last_name", "first_name"]},
        ),
    ]
