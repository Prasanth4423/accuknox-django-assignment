from django.http import HttpResponse
from django.urls import path


def home(request):
    return HttpResponse(
        "AccuKnox Django Trainee Assignment. "
        "Run: python manage.py run_proofs"
    )


urlpatterns = [path("", home)]
