from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
class Blog(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    image = models.ImageField(upload_to="blog_images/", blank=True, null=True)
    description = models.TextField(blank=True)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="liked_blogs", blank=True)
    shares = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="shared_blogs", blank=True)

class Comment(models.Model):
   
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name="blog_comments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    

class UserOTP(models.Model):
    # Ek user ka sirf ek hi active OTP ho sakta hai
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.otp_code}"



class Profile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    full_name = models.CharField(max_length=100, blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True, null=True)

    profile_picture = models.ImageField(upload_to='profile_pics/', default='default.jpg', blank=True, null=True)
    
    contact_number = models.CharField(max_length=15, blank=True, null=True)
    insta_link = models.URLField(max_length=255, blank=True, null=True)
    

    def __str__(self):
        return f"{self.user.username}'s Profile"