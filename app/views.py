from django.shortcuts import render,redirect
from app.models import PostModel,CategoryModel,CommentModel
from django.db.models import Q
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login,authenticate,logout
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.mail import send_mail

# Create your views here.
def index(request):
    posts = PostModel.objects.all().order_by('-created_at')
    search = request.GET.get("search","")
    if search:
        posts = posts.filter(
            Q(title__icontains=search)
            | Q(category__name__icontains=search)
            | Q(content__icontains=search)
        )
    context = {"posts": posts,"search":search,}
    return render(request,"index.html",context) 

def post_create(request):
    if request.method == "GET":
        categorys =  CategoryModel.objects.all()
        context = { "categorys": categorys,}
        return render(request,"post_create.html",context)
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        image = request.FILES.get("image")
        category = request.POST.get("category") 

        post = PostModel.objects.create(
            title = title,
            content = content,
            image = image,
            category_id = category,
        )
        post.save()
        messages.success(request, "Post successfully!")
        return redirect("post_list")

def post_list(request):
    posts = PostModel.objects.all()
    context = {"posts": posts,}
    return render(request,"post_list.html",context)

def post_update(request,pk):
    post = PostModel.objects.get(id=pk)
    categorys =  CategoryModel.objects.all()
    if request.method == "GET": 
        context = {"post": post, "categorys":categorys,}
        return render(request,"post_update.html",context)
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        image = request.FILES.get("image")
        category = request.POST.get("category")

        post.title = title
        post.category_id = category
        post.content = content
        if image: 
            if post.image:
                post.image.delete()
            post.image = image
        post.save()
        return redirect("post_list")
    

def post_delete(request,pk):
    post = PostModel.objects.get(id=pk)
    if request.method == "GET": 
        context = {"post": post,}
        return render(request,"post_delete.html",context)
    if request.method == "POST":
        if post.image:
            post.image.delete()
        post.delete()
        return redirect("post_list")
    

def post_details(request,pk):
    post = PostModel.objects.get(id=pk)
    comments = CommentModel.objects.filter(post_id = pk).order_by('-created_at')
    post.viewers.add(request.user)
    context = {"post":post,"comments":comments}
    return render(request,"post_details.html",context)

@login_required(login_url="login")
def category_create(request):
    if request.method == "GET":
        return render(request,"category_create.html")
    if request.method == "POST":
        name = request.POST.get("name")
        category = CategoryModel.objects.create(
            name = name,
        )
        category.save()
        messages.success(request, "Category create successfully!")
        return redirect("category_list")

def category_list(request):
    categorys = CategoryModel.objects.all()
    context = {"categorys": categorys,}
    return render(request,"category_list.html",context)

def category_update(request,pk):
    category = CategoryModel.objects.get(id=pk)
    if request.method == "GET": 
        context = {"category": category,}
        return render(request,"category_update.html",context)
    if request.method == "POST":
        name = request.POST.get("name")

        category.name = name
        category.save()
        return redirect("category_list")
    

def category_delete(request,pk):
    category = CategoryModel.objects.get(id=pk)
    if request.method == "GET": 
        context = {"category": category,}
        return render(request,"category_delete.html",context)
    if request.method == "POST":
        category.delete()
        return redirect("category_list")

def register(request):
    if request.method == "GET":
        if request.user.is_authenticated:
            messages.warning(request,"You're already logged in!")
            return redirect("home")
        return render(request,"register.html")
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if User.objects.filter(username=username).exists():
            messages.error(request,"Username already exists")
            return redirect('register')

        if password != confirm_password:
            messages.warning(request, "Password dose not match")
            return redirect('register')
        
        user = User.objects.create_superuser(
            username = username,
            email = email,
            password = password,
            )
        user.save()
        #users = User.object.all()
        subject = "New user register"
        message = f"""
        Name is {user.username},
        Email is{user.email}
        """
        email_from = settings.EMAIL_HOST_USER
        recipient_list = [user.email] #recipient_list = [user.email for user in users]
        send_mail(subject,message,email_from,recipient_list)
        messages.success(request, "Register successfully!")
        return redirect("login")

def login_view(request):
    if request.method == "GET":
        if request.user.is_authenticated:
            messages.warning(request,"You're already logged in!")
            return redirect("home")
        return render(request,"login.html")
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(username=username,password=password)
        # if user is not None:
        if user:
            login(request, user)
            messages.success(request, "Login successfully!")
            return redirect("home")
        else:
            messages.error(request, "Invalid credentials")
            return redirect("login")

def logout_view(request):
    logout(request)
    messages.success(request, "Logout successfully!")
    return redirect("home")

@login_required(login_url="login")
def change_password(request):
    if request.method == "GET":
        return render(request,"change_password.html")
    if request.method == "POST":
        current_password = request.POST.get("current_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.FILES.get("confirm_password")

        user = User.objects.get(id=request.user.id)
        if user.check_password(current_password):
            if new_password != current_password:
                if new_password != confirm_password:
                    user.set_password(new_password)
                    user.save()
                    messages.success(request,"Password was changed successfully!")
                    return redirect("home")
                else:
                    messages.warning(request,"Password does not match")
                    return redirect("change_password")
            else:
                messages.warning(request,"New Password and current password should not be same")
                return redirect("change_password")
        else:
            messages.error(request,"Current Password is incorrect")
            return redirect("change_password")

def comment_create(request, post_pk):
    if request.method == "POST":
        post = PostModel.objects.get(id=post_pk)
        author = request.user
        message = request.POST.get("message") 

        comment = CommentModel.objects.create(
            post_id = post.id,
            author_id = author.id,
            message = message,
        )
        comment.save()
        messages.success(request, "Comment successfully!")
        return redirect("post_details", post_pk)