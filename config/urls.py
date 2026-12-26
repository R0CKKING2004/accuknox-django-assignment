from django.http import JsonResponse
from django.urls import path


def index(request):
    return JsonResponse(
        {
            "project": "AccuKnox Django Trainee assignment",
            "run": "python manage.py run_assignment",
            "test": "python manage.py test",
        }
    )


urlpatterns = [path("", index)]
