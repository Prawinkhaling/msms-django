# tests.py
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import School
from django.contrib.auth.models import User


class SchoolAdminAPITests(APITestCase):
    """
    Test cases for School Admin API endpoints
    """
    
    def setUp(self):
        # Create admin user for authentication
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='adminpass123'
        )
        
        # Create test school data
        self.school_data = {
            'name': 'Test School',
            'slogan': 'Test Slogan',
            'code': 'TEST001',
            'address': 'Test Address',
            'phone': '+1234567890',
            'established_date': '2020-01-01',
            'is_active': True
        }
        
        self.school = School.objects.create(**self.school_data)
        self.list_url = reverse('school-list-create')
        self.detail_url = reverse('school-detail', kwargs={'pk': self.school.pk})
        self.restore_url = reverse('school-restore', kwargs={'pk': self.school.pk})
        
        # Authenticate as admin
        self.client.force_authenticate(user=self.admin_user)
    
    def test_list_schools(self):
        """Test listing schools with pagination"""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('data', response.data)
    
    def test_create_school_success(self):
        """Test successful school creation"""
        data = self.school_data.copy()
        data['code'] = 'NEW001'  # Unique code
        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(School.objects.count(), 2)
    
    def test_create_school_duplicate_code(self):
        """Test school creation with duplicate code fails"""
        response = self.client.post(self.list_url, self.school_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_retrieve_school(self):
        """Test retrieving a single school"""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['name'], self.school.name)
    
    def test_update_school(self):
        """Test full school update"""
        data = self.school_data.copy()
        data['name'] = 'Updated School Name'
        response = self.client.put(self.detail_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.school.refresh_from_db()
        self.assertEqual(self.school.name, 'Updated School Name')
    
    def test_partial_update_school(self):
        """Test partial school update"""
        data = {'name': 'Partially Updated Name'}
        response = self.client.patch(self.detail_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.school.refresh_from_db()
        self.assertEqual(self.school.name, 'Partially Updated Name')
    
    def test_soft_delete_school(self):
        """Test soft delete functionality"""
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.school.refresh_from_db()
        self.assertFalse(self.school.is_active)
    
    def test_restore_school(self):
        """Test restoring a soft-deleted school"""
        # First soft delete
        self.school.is_active = False
        self.school.save()
        
        # Then restore
        response = self.client.post(self.restore_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.school.refresh_from_db()
        self.assertTrue(self.school.is_active)
    
    def test_search_functionality(self):
        """Test search functionality"""
        url = f"{self.list_url}?search=Test"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_unauthorized_access(self):
        """Test that non-admin users cannot access endpoints"""
        regular_user = User.objects.create_user(
            username='regular',
            password='regularpass123'
        )
        self.client.force_authenticate(user=regular_user)
        
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)