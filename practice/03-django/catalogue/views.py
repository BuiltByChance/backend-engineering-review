from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET
from .models import Book

@require_GET
def index(request):
    items = Book.objects.order_by("pk")
    return render(request, "catalogue/index.html", {"items": items})

@require_GET
def show(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, "catalogue/show.html", {"book": book})
