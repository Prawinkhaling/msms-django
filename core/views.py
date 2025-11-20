# views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import School
from .serializers import *
from .pagination import SchoolPagination
from django.contrib.auth import authenticate
from .utils import *
from .permissions import IsStudent, IsParent, IsTeacher, HasSchoolAccess, IsSystemAdmin,IsAuthenticated

class LoginAPIView(APIView):
    permission_classes = []
    def post(self, request):
        print("######################################")
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data.get("email")
            password = serializer.validated_data.get("password")
            user = authenticate(username=email, password=password)

            try:
                # schooladmin_user = user.admin_profile
                if user:
                    resp = get_tokens_for_user(user)
                else:
                    resp = {
                        "message": "Pending or Suspended account.."
                    }
            except Exception as e:
                print(e)
                resp = {
                    "message": "Invalid credentials of the Customer.."
                }
            print(resp)
        else:
            resp = {
                "message": "Missing information"
            }
        return Response(resp)
    

class GetCurrentUserView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Get current authenticated user's details
        """
        try:
            serializer = LoginSerializer(request.user)
            return Response(serializer.data)
        except Exception as e:
            return Response(
                {'error': 'Failed to fetch user data'}, 
                status=status.HTTP_400_BAD_REQUEST
            )


class SchoolAdminAPIView(APIView):
    """
    Admin API View for School CRUD operations
    Requires admin permissions for all operations
    """
    permission_classes = [IsSystemAdmin]
    
    pagination_class = SchoolPagination
    
    def get_paginated_response(self, data):
        """Helper method to return paginated responses"""
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(data, self.request)
        if page is not None:
            serializer = SchoolSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)
        serializer = SchoolSerializer(data, many=True)
        return Response(serializer.data)
    
    def get(self, request, pk=None):
        """
        Handle GET requests:
        - If pk provided: retrieve single school
        - Else: list all schools with filtering, search, and pagination
        """
        if pk:
            # Retrieve single school
            school = get_object_or_404(School, pk=pk)
            serializer = SchoolSerializer(school)
            return Response({
                'status': 'success',
                'data': serializer.data
            }, status=status.HTTP_200_OK)
        else:
            # List schools with filtering and pagination
            queryset = School.objects.all()
            
            # Apply search filter
            search_query = request.GET.get('search', None)
            if search_query:
                queryset = queryset.filter(
                    Q(name__icontains=search_query) |
                    Q(code__icontains=search_query) |
                    Q(slogan__icontains=search_query) |
                    Q(address__icontains=search_query)
                )
            
            # Apply active status filter
            is_active = request.GET.get('is_active', None)
            if is_active is not None:
                if is_active.lower() in ['true', '1', 'yes']:
                    queryset = queryset.filter(is_active=True)
                elif is_active.lower() in ['false', '0', 'no']:
                    queryset = queryset.filter(is_active=False)
            
            # Apply ordering
            ordering = request.GET.get('ordering', '-created_at')
            if ordering:
                queryset = queryset.order_by(ordering)
            
            return self.get_paginated_response(queryset)
    
    def post(self, request):
        """Create a new school"""
        serializer = SchoolSerializer(data=request.data)
        if serializer.is_valid():
            school = serializer.save()
            return Response({
                'status': 'success',
                'message': 'School created successfully',
                'data': SchoolSerializer(school).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'status': 'error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def put(self, request, pk):
        """Full update of a school"""
        school = get_object_or_404(School, pk=pk)
        serializer = SchoolSerializer(school, data=request.data)
        if serializer.is_valid():
            updated_school = serializer.save()
            return Response({
                'status': 'success',
                'message': 'School updated successfully',
                'data': SchoolSerializer(updated_school).data
            }, status=status.HTTP_200_OK)
        
        return Response({
            'status': 'error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def patch(self, request, pk):
        """Partial update of a school"""
        school = get_object_or_404(School, pk=pk)
        serializer = SchoolSerializer(school, data=request.data, partial=True)
        if serializer.is_valid():
            updated_school = serializer.save()
            return Response({
                'status': 'success',
                'message': 'School updated successfully',
                'data': SchoolSerializer(updated_school).data
            }, status=status.HTTP_200_OK)
        
        return Response({
            'status': 'error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        """
        Soft delete a school (sets is_active=False)
        Since model has is_active field, we implement soft delete
        """
        school = get_object_or_404(School, pk=pk)
        
        if not school.is_active:
            return Response({
                'status': 'error',
                'message': 'School is already inactive'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        school.is_active = False
        school.save()
        
        return Response({
            'status': 'success',
            'message': 'School deactivated successfully'
        }, status=status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            return Response(
                {'message': 'Successfully logged out'}, 
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {'error': 'Invalid token'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        

class SchoolRestoreAPIView(APIView):
    """
    Separate endpoint to restore soft-deleted schools
    """
    permission_classes = [IsAdminUser]
    
    def post(self, request, pk):
        """Restore a soft-deleted school"""
        school = get_object_or_404(School, pk=pk)
        
        if school.is_active:
            return Response({
                'status': 'error',
                'message': 'School is already active'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        school.is_active = True
        school.save()
        
        return Response({
            'status': 'success',
            'message': 'School restored successfully',
            'data': SchoolSerializer(school).data
        }, status=status.HTTP_200_OK)