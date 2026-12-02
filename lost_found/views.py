from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import LostFoundItemForm
from .models import LostFoundItem

PAGE_SIZE = 9


def _build_list_context(request, queryset, default_status):
    """Terapkan pencarian dan filter dari query string, lalu bagi per halaman."""
    q = request.GET.get("q", "").strip()
    kind = request.GET.get("jenis", "")
    category = request.GET.get("kategori", "")
    status = request.GET.get("status", default_status)

    valid_kinds = {value for value, _ in LostFoundItem.KIND_CHOICES}
    valid_categories = {value for value, _ in LostFoundItem.CATEGORY_CHOICES}
    valid_statuses = {value for value, _ in LostFoundItem.STATUS_CHOICES}

    if q:
        queryset = queryset.filter(
            Q(title__icontains=q)
            | Q(description__icontains=q)
            | Q(location__icontains=q)
        )
    if kind in valid_kinds:
        queryset = queryset.filter(kind=kind)
    else:
        kind = ""
    if category in valid_categories:
        queryset = queryset.filter(category=category)
    else:
        category = ""
    if status in valid_statuses:
        queryset = queryset.filter(status=status)
    else:
        status = "all"

    page_obj = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return {
        "page_obj": page_obj,
        "filters": {"q": q, "kind": kind, "category": category, "status": status},
        "kind_choices": [("", "Semua jenis")] + LostFoundItem.KIND_CHOICES,
        "category_choices": [("", "Semua kategori")] + LostFoundItem.CATEGORY_CHOICES,
        "status_choices": [("all", "Semua status")] + LostFoundItem.STATUS_CHOICES,
        "querystring": params.urlencode(),
    }


def item_list(request):
    queryset = LostFoundItem.objects.select_related("reporter")
    context = _build_list_context(request, queryset, default_status=LostFoundItem.OPEN)
    context["mine"] = False
    return render(request, "lost_found/item_list.html", context)


@login_required
def my_items(request):
    queryset = LostFoundItem.objects.filter(reporter=request.user)
    context = _build_list_context(request, queryset, default_status="all")
    context["mine"] = True
    return render(request, "lost_found/item_list.html", context)


def item_detail(request, pk):
    item = get_object_or_404(
        LostFoundItem.objects.select_related("reporter"),
        pk=pk,
    )
    is_owner = request.user.is_authenticated and item.reporter_id == request.user.id
    return render(
        request,
        "lost_found/item_detail.html",
        {"item": item, "is_owner": is_owner},
    )


@login_required
def item_create(request):
    if request.method == "POST":
        form = LostFoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.reporter = request.user
            item.save()
            messages.success(request, "Laporan berhasil dipasang.")
            return redirect("lost_found:detail", pk=item.pk)
    else:
        initial_kind = request.GET.get("jenis")
        initial = {}
        if initial_kind in (LostFoundItem.LOST, LostFoundItem.FOUND):
            initial["kind"] = initial_kind
        form = LostFoundItemForm(initial=initial)

    return render(request, "lost_found/item_form.html", {"form": form})


@login_required
def item_update(request, pk):
    item = get_object_or_404(LostFoundItem, pk=pk, reporter=request.user)
    old_image_name = item.image.name

    if request.method == "POST":
        form = LostFoundItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            item = form.save()
            # Hapus foto lama dari storage kalau sudah diganti atau dihapus.
            if old_image_name and old_image_name != item.image.name:
                item.image.storage.delete(old_image_name)
            messages.success(request, "Laporan berhasil diperbarui.")
            return redirect("lost_found:detail", pk=item.pk)
    else:
        form = LostFoundItemForm(instance=item)

    return render(
        request,
        "lost_found/item_form.html",
        {"form": form, "item": item},
    )


@login_required
@require_POST
def item_toggle_resolved(request, pk):
    item = get_object_or_404(LostFoundItem, pk=pk, reporter=request.user)
    if item.is_resolved:
        item.status = LostFoundItem.OPEN
        messages.success(request, "Laporan dibuka kembali.")
    else:
        item.status = LostFoundItem.RESOLVED
        messages.success(request, "Laporan ditandai selesai.")
    item.save(update_fields=["status", "updated_at"])
    return redirect("lost_found:detail", pk=item.pk)


@login_required
@require_POST
def item_delete(request, pk):
    item = get_object_or_404(LostFoundItem, pk=pk, reporter=request.user)
    if item.image:
        item.image.delete(save=False)
    item.delete()
    messages.success(request, "Laporan dihapus.")
    return redirect("lost_found:mine")