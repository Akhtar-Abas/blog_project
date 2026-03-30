from rest_framework import serializers
from .models import Blog, Comment, Profile  


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username') 

    class Meta:
        model = Comment
        fields = ['id', 'username', 'text', 'created_at']

class BlogSerializer(serializers.ModelSerializer):
    blog_comments = CommentSerializer(many=True, read_only=True)
    

    class Meta:
        model = Blog

        fields = [
            'id', 'title', 'image', 'description', 'blog_comments'
        ]

class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = Profile
        fields = ['username', 'email', 'full_name', 'bio', 'profile_picture', 'contact_number', 'insta_link']