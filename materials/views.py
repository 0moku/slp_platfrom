from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Material, UserProfile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.views.decorators.clickjacking import xframe_options_sameorigin

def index(request):
    categories = Category.objects.filter(parent=None).prefetch_related('children')
    context = {
        'categories': categories,
    }
    return render(request, 'materials/index.html', context)

def detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    materials = Material.objects.filter(category=category)
    
    is_subscribed = False # 기본은 '잠금'

    # 로그인한 유저만 검사
    if request.user.is_authenticated:
        print(f"🧐 [디버깅] 접속자: {request.user.username}") # 터미널 확인용
        
        # 1. 관리자(Superuser)라면? -> 무조건 통과!
        if request.user.is_superuser:
            is_subscribed = True
            print("   -> 관리자 계정입니다. 프리패스 적용! 👑")
            
        # 2. 일반 유저라면? -> 프로필과 만료일 확인
        elif hasattr(request.user, 'userprofile'):
            expiry_date = request.user.userprofile.subscription_expiry
            print(f"   -> 유저 프로필 발견! 만료일: {expiry_date}")
            
            if request.user.userprofile.is_subscribed:
                is_subscribed = True
                print("   -> 구독 기간이 남았습니다. (통과) ✅")
            else:
                print("   -> 구독 기간이 지났거나 설정되지 않았습니다. (차단) ❌")
        else:
            print("   -> 이 유저는 프로필(UserProfile) 자체가 없습니다. (차단) ⚠️")

    context = {
        'category': category,
        'materials': materials,
        'is_subscribed': is_subscribed,
    }
    return render(request, 'materials/detail.html', context)

def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            return redirect('materials:index')
    else:
        form = UserCreationForm()
    
    context = {'form': form}
    return render(request, 'materials/signup.html', context)

@xframe_options_sameorigin
def pdf_view(request, pk):
    material = get_object_or_404(Material, pk=pk)
    
    # 보안 검사: 로그인 안 했거나, 구독 안 했으면 튕겨냄 (관리자는 제외)
    if not request.user.is_superuser:
        if not request.user.is_authenticated:
            return redirect('login')
        
        # 프로필이 없거나 구독이 만료된 경우
        if not hasattr(request.user, 'userprofile') or not request.user.userprofile.is_subscribed:
            return redirect('materials:detail', pk=pk) # 다시 상세 페이지로 돌려보냄

    context = {
        'material': material,
    }
    return render(request, 'materials/pdf_view.html', context)