from django.contrib.auth import authenticate, get_user_model
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
    parser_classes,
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Blog
from .serializers import BlogSerializer
from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import Blog
from rest_framework.permissions import IsAuthenticated
from .models import Blog, Comment
from rest_framework.decorators import api_view, permission_classes
import random
from django.core.mail import send_mail
from django.conf import settings
from .models import UserOTP
from .models import Profile
User = get_user_model()


import random
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework import status
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from .models import UserOTP

@api_view(["POST"])
@permission_classes([AllowAny])
def signup(request):
    # Variables ko extract karna
    user_name = request.data.get("username")
    user_password = request.data.get("password")
    user_email = request.data.get("email")

    # 1. Validation Check
    if not user_name or not user_password or not user_email:
        return Response({"error": "Username, Password aur Email are required"}, status=status.HTTP_400_BAD_REQUEST)

    # 2. Duplicate Check
    if User.objects.filter(email=user_email).exists():
        return Response({"error": "User already exists with this email"}, status=status.HTTP_400_BAD_REQUEST)


    try:
        
        user = User.objects.create_user(username=user_name, password=user_password, email=user_email)
        user.is_active = False 
        user.save()

        otp = str(random.randint(100000, 999999)) 
        UserOTP.objects.create(user=user, otp_code=otp)

        subject = "Verify Your Account - MyBlog"
        
        message = f"Assalam-o-Alaikum {user_name},\n\nHere is your verification code: {otp}\n\nUse this code to verify your account."
        
        send_mail(subject, message, settings.EMAIL_HOST_USER, [user_email])
        
        return Response({
            "message": "Signup successful! Please check your email for OTP."
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
       
        if 'user' in locals(): 
            user.delete()
        return Response({
            "error": f"Email bhejne mein masla hua: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["POST"])
@permission_classes([AllowAny])
def verify_otp(request):
    username = request.data.get("username")
    otp_entered = request.data.get("otp")

    if not username or not otp_entered:
        return Response({"error": "Opt and name must be required"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(username=username)
        user_otp = UserOTP.objects.get(user=user)

        # Match logic
        if user_otp.otp_code == otp_entered:
            user.is_active = True  # Account Unlock ho gaya!
            user.save()
            user_otp.delete()      # OTP ka kaam khatam, delete kar dein
            
            return Response({"message": "Account verified! Now you may login."}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Code is worng"}, status=status.HTTP_400_BAD_REQUEST)

    except User.DoesNotExist:
        return Response({"error": "Sorry User is not exit"}, status=status.HTTP_404_NOT_FOUND)
    except UserOTP.DoesNotExist:
        return Response({"error": "For this there is no otp generated "}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def login(request):
    u_name = request.data.get("username")
    pass_word = request.data.get("password")

    if not u_name or not pass_word:
        return Response(
            {"error": "Username and password are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(username=u_name, password=pass_word)

    if not user:
        return Response(
            {"error": "Invalid username or password"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    refresh = RefreshToken.for_user(user)

    return Response(
        {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        },
        status=status.HTTP_200_OK,
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated]) 
@parser_classes([MultiPartParser, FormParser]) 
def upload_blog(request):
    u_title = request.data.get('title')
    u_description = request.data.get('description')
    u_image = request.FILES.get('image') 

    if not u_title:
        return Response({"error": "Title is required!"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        
        blog = Blog.objects.create(
            owner=request.user,
            title=u_title,
            description=u_description,
            image=u_image
        )

     
        serializer = BlogSerializer(blog)
        
        return Response({
            "message": "Blog posted successfully!",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated]) 
def list_blog(request):
   
    blogs_queryset = Blog.objects.all() 
    user = request.user  
    
    custom_data = []

    
    for blog in blogs_queryset:
        
        blog_info = {
            "id": blog.id,
            "title": blog.title,
            "description": blog.description,
            "image": blog.image.url if blog.image else None,
            
            "is_liked": blog.likes.filter(id=user.id).exists(),
            "is_commented": blog.blog_comments.filter(user=user).exists(),
            "is_shared": blog.shares.filter(id=user.id).exists(),
            
            "likes_count": blog.likes.count(),
            "comments_count": blog.blog_comments.count(),
            "shares_count": blog.shares.count(),
        }
        

        custom_data.append(blog_info)


    return Response(custom_data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated]) 
def like(request, blog_id):

    blog = get_object_or_404(Blog, id=blog_id)
    login_user = request.user
    if blog.likes.filter(id=login_user.id).exists():
        return Response({
            "like":"already liked"

        })
    else:
        
        blog.likes.add(login_user)
    return Response({
        "total_likes": blog.likes.count(),
        "like":"True"
    
    }, status=200)


@api_view(['POST'])
@permission_classes([IsAuthenticated]) 
def comment(request, blog_id):
    
    blog = get_object_or_404(Blog, id=blog_id)
    login_user = request.user
  
    str_comment_text = request.data.get('comment') #data from postman

    if not str_comment_text:
        return Response({"error": "Comment text is required"}, status=400)


    
    new_comment = Comment.objects.create(
        blog=blog,
        user=login_user,
        text=str_comment_text
    )

    return Response({
        "message": "Comment added successfully",
        "comment_id": new_comment.id,
        "comment": new_comment.text,
        "user": login_user.username,
        "total_comments": blog.blog_comments.count() 
    }, status=201)

@api_view(['POST'])
@permission_classes([IsAuthenticated]) 
def share(request, blog_id):

    blog_obj = get_object_or_404(Blog, id=blog_id)
    login_user = request.user
    login_user_id =login_user.id
    
    if blog_obj.shares.filter(login_user_id).exists():
        return Response({
            "like":"already shared"

        })
    else:
        
        blog_obj.shares.add(login_user)


    return Response({
        
        "total_shares": blog_obj.shares.count(),
        "share":"True"
    
    }, status=200)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_blog_detail(request, blog_id):
    
    blog_obj = get_object_or_404(Blog, id=blog_id)
    
    
    serializer = BlogSerializer(blog_obj)
    data = serializer.data 
    
    data['owner_name'] = blog_obj.owner.username

    data['likes_detail'] = [
        {"id": person.id, "username": person.username} for person in blog_obj.likes.all()
    ]
    data['shares_detail'] = [
        {"id": person.id, "username": person.username} for person in blog_obj.shares.all()
    ]

    data['is_liked_by_me'] = blog_obj.likes.filter(id=request.user.id).exists()
    data['is_shared_by_me'] = blog_obj.shares.filter(id=request.user.id).exists()
    # data['is_comment_by_me'] = blog_obj.blog_comments.filter(id=request.user.id).exists()
    
    data['likes_count'] = blog_obj.likes.count()
    data['shares_count'] = blog_obj.shares.count()
    data['comments_count'] = blog_obj.blog_comments.count()

    return Response(data, status=status.HTTP_200_OK)


#profile
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser]) 
def create_or_update_profile(request):
    login_user = request.user
    
    # 1. Profile dhoondna ya nayi banana (User ke sath link karke)
    profile, created = Profile.objects.get_or_create(user=login_user)

    # 2. Data request se nikalna
    f_name = request.data.get('full_name')
    u_bio = request.data.get('bio')
    u_pic = request.FILES.get('profile_picture') # Photo ke liye FILES use hota hai
    u_contact = request.data.get('contact_number')
    u_insta = request.data.get('insta_link')

    # 3. Validation (Optional: Check karein ke name khali na ho)
    if not f_name and created:
        return Response({"error": "First time must be fill all data!"}, status=400)

    try:
        # 4. Fields ko update karna (Sirf wo jo user bhej raha hai)
        if f_name: profile.full_name = f_name
        if u_bio: profile.bio = u_bio
        if u_pic: profile.profile_picture = u_pic
        if u_contact: profile.contact_number = u_contact
        if u_insta: profile.insta_link = u_insta

        profile.save()

        # 5. Response mein wahi style jo aapne Blog mein rakha tha
        return Response({
            "message": "Profile created/updated successfully!",
            "profile_details": {
                "username": login_user.username,
                "full_name": profile.full_name,
                "bio": profile.bio,
                "profile_picture": profile.profile_picture.url if profile.profile_picture else None,
                "contact": profile.contact_number,
                "instagram": profile.insta_link
            }
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({"error": f"Something wrong: {str(e)}"}, status=500)
    

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_profile_info(request):
    login_user = request.user
    
    try:
        
        profile = Profile.objects.get(user=login_user)
        
       
        profile.full_name = ""
        profile.bio = ""
        profile.contact_number = ""
        profile.insta_link = ""
        
        if profile.profile_picture and profile.profile_picture.name != 'default.jpg':
            profile.profile_picture.delete(save=False)
            profile.profile_picture = None
            
        profile.save()
        
        return Response({
            "message": "Profile information has been cleared successfully!",
            "status": "Reset"
        }, status=status.HTTP_200_OK)
        
    except Profile.DoesNotExist:
        return Response({"error": "Profile records not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=500)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    try:
        login_user = request.user

        profile = Profile.objects.get(user=login_user)

        profile_data = {
            "username": login_user.username,
            "full_name": profile.full_name or "N/A",
            "bio": profile.bio or "No bio",
            "profile_picture": profile.profile_picture.url if profile.profile_picture else None,
            "contact": profile.contact_number,
            "instagram": profile.insta_link or "N/A",
            "is_my_profile": True 
        }

        return Response(profile_data, status=status.HTTP_200_OK)

    except Profile.DoesNotExist:
        return Response({
            "error": "Profile not found. Please create profile first."
        }, status=404)

    except Exception as e:
        return Response({"error": str(e)}, status=500)