from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages

from .models import Category
from .forms import CategoryCreateForm


# ================= LIST + CREATE =================
class CategoryListCreateView(LoginRequiredMixin, View):
    template_name = 'categories/category_list_create.html'

    def get(self, request):
        categories = Category.objects.filter(user=request.user)
        form = CategoryCreateForm(user=request.user)
        return render(request, self.template_name, {
            'categories': categories,
            'form': form
        })

    def post(self, request):
        form = CategoryCreateForm(request.POST, user=request.user)
        categories = Category.objects.filter(user=request.user)

        if form.is_valid():
            form.save()
            messages.success(request, "Category muvaffaqiyatli yaratildi")
            return redirect('categories:category_list')

        return render(request, self.template_name, {
            'categories': categories,
            'form': form
        })


# ================= DETAIL + UPDATE + DELETE =================
class CategoryDetailView(LoginRequiredMixin, View):
    template_name = 'categories/category_detail.html'

    def get(self, request, pk):
        category = get_object_or_404(Category, id=pk, user=request.user)
        return render(request, self.template_name, {'category': category})

    def post(self, request, pk):
        category = get_object_or_404(Category, id=pk, user=request.user)


        if "update" in request.POST:
            name = request.POST.get('name')
            if name:
                category.name = name
                category.save()
                messages.success(request, "Category yangilandi")
            return redirect('categories:category_detail', pk=category.id)


        if "delete" in request.POST:
            category.delete()
            messages.success(request, "Category o‘chirildi")
            return redirect('categories:category_list')

        return redirect('categories:category_detail', pk=category.id)
