from django.db import models
from django.contrib.auth.models import AbstractUser,Group,Permission

# Create your models here.
class CustomerModel(AbstractUser):
    is_admin = models.BooleanField(default=False)
    ##########below code is optional since modelClass name is similar to inbuilt user classnmae

    def __str__(self):
        return self.username

class CategoryModel(models.Model):
    categoryName = models.CharField(max_length=100)
    def __str__(self):
        return self.categoryName

class BrandModel(models.Model):
    brandName = models.CharField(max_length=100)
    def __str__(self):
        return self.brandName
class ProductModel(models.Model):
    category = models.ForeignKey(CategoryModel,on_delete=models.CASCADE,related_name='category')
    brand = models.ForeignKey(BrandModel,on_delete=models.CASCADE,related_name='brand')
    productName = models.CharField(max_length=100)
    sdescription= models.CharField(max_length=1000)
    description = models.TextField()
    price = models.IntegerField()
    discount = models.IntegerField()
    isFeatured = models.BooleanField(default=False)
    isNew = models.BooleanField(default=False)

    def __str__(self):
        return self.productName
    def discounted_price(self):
        if self.discount > 0:
            return int(self.price - (self.price * self.discount / 100))
        return self.price

class ProductImageModel(models.Model):
    product = models.ForeignKey(ProductModel,on_delete=models.CASCADE,related_name='productimage')
    productImages = models.ImageField(upload_to='productImages/')

class WishlistModel(models.Model):
    user = models.ForeignKey(CustomerModel,on_delete=models.CASCADE,related_name='wishlist')
    products = models.ForeignKey(ProductModel,on_delete=models.CASCADE,related_name='wishlist')
    class Meta:
        unique_together = ('user','products')
    def __str__(self):
        return f"{self.user} - {self.products}"
class CartModel(models.Model):
    user = models.ForeignKey(CustomerModel,on_delete=models.CASCADE,related_name='cart')
    products = models.ForeignKey(ProductModel,on_delete=models.CASCADE,related_name='cart')
    quantity = models.PositiveIntegerField(default=1)
    def  total_price(self):
        return self.products.price * self.quantity

    class Meta:
        unique_together = ('user','products')

class OrderModel(models.Model):
    STATUS_CHOICES = [
        ('pending','PENDING'),
        ('packed','PACKED'),
        ('delivered','DELIVERED'),
        ('rejected','REJECTED'),
        ('ordered','ORDERED'),]
    user = models.ForeignKey(CustomerModel,on_delete=models.CASCADE,related_name='order')
    full_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=10)
    address = models.TextField()
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=10)

    total_price = models.DecimalField(max_digits=10,decimal_places=2)
    status = models.CharField(choices=STATUS_CHOICES,max_length=20,default='pending')
    placed_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id}"

class OrderItem(models.Model):
    order = models.ForeignKey(OrderModel,on_delete=models.CASCADE,related_name='orderitem')
    product = models.ForeignKey(ProductModel,on_delete=models.CASCADE,related_name='product')
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10,decimal_places=2)

    def subtotal(self):
        return self.price * self.quantity


