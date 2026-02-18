from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.template.context_processors import request

from .forms import *
from .models import *
from django.http import HttpResponse, JsonResponse


# Create your views here.
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_admin = False
            user.save()
            messages.success(request,'Registration Successful.Please log in')
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request,'register.html',{'form':form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request,data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_admin:
                return redirect('manage')
            else:
                return redirect('home')
        else:
            messages.error(request,'Invalid username or password')

    else:
        form = LoginForm()
    return render(request,'login.html',{'form':form})

def logout_view(request):
    logout(request)
    return redirect('login')

def manage(request):
    return render(request,'manage.html')

def home(request):
    query = request.GET.get('q')

    cart_count = 0
    if request.user.is_authenticated:
        cart_count = CartModel.objects.filter(user=request.user).count()

    if query:
        products = ProductModel.objects.filter(Q(productName__icontains=query) |
            Q(sdescription__icontains=query)|Q(description__icontains=query) |
            Q(category__categoryName__icontains=query) |Q(brand__brandName__icontains=query)).distinct().prefetch_related('productimage')
        return render(request,'home.html',
                      {'search_products':products,
                                'query':query,
                                'cart_count':cart_count})
    featured_products = ProductModel.objects.filter(isFeatured=True).distinct().prefetch_related('productimage')
    new_products = ProductModel.objects.filter(isNew=True).distinct().prefetch_related('productimage')
    context={
        'featured_products':featured_products,
        'new_products':new_products,
        'cart_count':cart_count
    }

    return render(request,'home.html',context)


def manage_category(request):
    categories = CategoryModel.objects.all()
    if categories:
       return render(request,'manage_category.html',{'categories':categories})
    else:
        return redirect('add_category')

def add_category(request):
    message = None
    if request.method == 'POST':
        category_name = request.POST.get('categoryName')
        if category_name:
            CategoryModel.objects.create(categoryName=category_name)
            message ="Category added Successfully"
        else:
            message ="Category not added"

    return render(request,'add_category.html',{"message":message})

def manage_brand(request):
    brands = BrandModel.objects.all()
    if brands:
        return render(request,'manage_brand.html',{'brands':brands})
    return render(request,'manage_brand.html')

def add_brand(request):
    message = None
    if request.method == 'POST':
        brand_name = request.POST.get('brandName')
        if brand_name:
            BrandModel.objects.create(brandName=brand_name)
            message ="Brand added Successfully"
        else:
            message ="Brand not added"
    return render(request,'add_brand.html',{"message":message})

def manage_product(request):
    products= ProductModel.objects.select_related('category','brand')

    return render(request,'manage_product.html',{'products':products})

def add_product(request):
    message = None
    categoryName=CategoryModel.objects.all()
    brandName=BrandModel.objects.all()
    if request.method == 'POST':
        is_Featured = bool(request.POST.get('isFeatured'))
        is_New = bool(request.POST.get('isNew'))
        category_name = request.POST.get('category')
        brand_name = request.POST.get('brand')
        category,_ = CategoryModel.objects.get_or_create(categoryName=category_name)
        brand,_ = BrandModel.objects.get_or_create(brandName=brand_name)

        product = ProductModel.objects.create(
            category=category,
            brand=brand,
            productName=request.POST.get('productName'),
            sdescription=request.POST.get('sdescription'),
            description=request.POST.get('description'),
            price=request.POST.get('price'),
            discount=request.POST.get('discount'),
            isFeatured=is_Featured,
            isNew=is_New,
        )

        #Multiple images
        productImage = request.FILES.getlist('productImages')
        for image in productImage:
            ProductImageModel.objects.create(product=product,productImages=image)

        messages.success(request, "Product added successfully!")
        return redirect('add_product')

    return render(request,'add_product.html',{"categoryName":categoryName,"brandName":brandName})
@staff_member_required
def manage_order(request):
    orders = OrderModel.objects.all().order_by('-placed_on')
    return render(request, 'manage_order.html', {'orders': orders})

def delete_category(request,id):
    category = get_object_or_404(CategoryModel,id=id)
    category.delete()
    return redirect('manage_category')
def delete_brand(request,id):
    brand = get_object_or_404(BrandModel,id=id)
    brand.delete()
    return redirect('manage_brand')
def deleteProduct(request,id):
    product = get_object_or_404(ProductModel,id=id)
    product.delete()
    return redirect('manage_product')

@login_required
def add_to_cart(request):
    product_id = request.POST.get('product_id')

    cart, created = CartModel.objects.get_or_create(
        user=request.user,
        products_id=product_id
    )

    if not created:
        cart.quantity += 1
        cart.save()

    cart_count = CartModel.objects.filter(user=request.user).count()

    return JsonResponse({
        'status': 'success',
        'message': 'Added to cart 🛒',
        'cart_count': cart_count
    })
@login_required
def add_to_wishlist(request):
    product_id = request.POST.get('product_id')

    wishlist, created = WishlistModel.objects.get_or_create(
        user=request.user,
        products_id=product_id   # or product_id if field is named product
    )

    return JsonResponse({
        'status': 'success',
        'message': 'Added to wishlist ❤️'
    })

@login_required
def view_cart(request):
    cart_items = CartModel.objects.filter(user=request.user).select_related('products')

    # cart_count = cart_items.count()

    total_price = 0
    for item in cart_items:
        total_price += item.products.price * item.quantity

    context = {
        'cart_items': cart_items,
        # 'cart_count': cart_count,
        'total_price': total_price
    }

    return render(request, 'cart.html', context)
@login_required
def view_wishlist(request):
    wishlist_items = WishlistModel.objects.filter(
        user=request.user
    ).select_related('products').prefetch_related('products__productimage')

    context = {
        'wishlist_items': wishlist_items
    }
    return render(request, 'wishlist.html', context)

@login_required
def checkout(request):
    cart_items = CartModel.objects.filter(user=request.user)

    if not cart_items.exists():
        messages.warning(request, "Your cart is empty")
        return redirect('home')

    # total_price = sum(item.total_price() for item in cart_items)
    total_price = sum(item.products.price * item.quantity for item in cart_items)

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        postal_code = request.POST.get('postal_code')
        payment_method = request.POST.get('payment_method')

        # ✅ 1. Create Order
        order = OrderModel.objects.create(
            user=request.user,
            full_name=full_name,
            phone_number=phone,
            address=address,
            city=city,
            postal_code=postal_code,
            total_price=total_price,
            status='ordered'
        )

        # ✅ 2. Create Order Items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.products,
                quantity=item.quantity,
                price=item.products.price
            )

        # ✅ Clear cart
        cart_items.delete()

        # ✅ Success message
        messages.success(request, "🎉 Order placed successfully!")

        return redirect('order_success')

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })
@login_required
def order_success(request):
    return render(request, 'order_success.html')

@staff_member_required
def update_order(request, order_id):
    order = OrderModel.objects.get(id=order_id)

    if request.method == 'POST':
        order.status = request.POST.get('status')
        order.save()

    return redirect('manage_order')

@login_required
def my_orders(request):
    orders = OrderModel.objects.filter(user=request.user).order_by('-placed_on')
    return render(request, 'my_orders.html', {'orders': orders})
@login_required
def cart_delete(request, item_id):
    cart_item = get_object_or_404(
        CartModel,
        id=item_id,
        user=request.user
    )
    cart_item.delete()
    return redirect('view_cart')

@login_required
def add_wishlist_to_cart(request, product_id):
    product = get_object_or_404(ProductModel, id=product_id)

    cart_item, created = CartModel.objects.get_or_create(
        user=request.user,
        products=product,
        defaults={'quantity': 1}
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    # remove from wishlist after adding to cart (optional but common)
    WishlistModel.objects.filter(
        user=request.user,
        products=product
    ).delete()

    messages.success(request, "Added to cart 🛒")
    return redirect('view_wishlist')

@login_required
def remove_from_wishlist(request, item_id):
    wishlist_item = get_object_or_404(
        WishlistModel,
        id=item_id,
        user=request.user
    )
    wishlist_item.delete()

    messages.success(request, "Removed from wishlist ❤️")
    return redirect('view_wishlist')
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully 👋")
    return redirect('home')

