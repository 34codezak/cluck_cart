from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count
from orders.models import Order

def is_staff(u):
    return u.is_authenticated and u.is_staff

@user_passes_test(is_staff, login_url='customer_login')
def dashboard(request):
    orders = Order.objects.all().order_by('created_at')
    stats = {
        'total_orders': orders.count(),
        'pending': orders.filter(status='pending').count(),
        'preparing': orders.filter(status='preparing').count(),
        'ready': orders.filter(status='ready').count(),
        'revenue': orders.filter(status='delivered').aggregate(Sum('total'))['total__sum'] or 0,
    }
    return render(request, 'admin_panel/dashboard.html', {'orders': orders[:20], 'stats': stats})

@user_passes_test(is_staff, login_url='customer_login')
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS):
            order.status  = new_status
            order.save()
            messages.success(request, f"Order #{order.id} → {order.get_status_display()}")
        
        return redirect('staff_order_detail', order_id=order.id)
    
    return render(request, 'admin_panel/order_detail.html', {'order': order})
