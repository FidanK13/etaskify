from django.test import TestCase

from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import User, Organization

class AuthTests(APITestCase):
    def test_signup(self):
        url = reverse("signup")
        data = {
            "org_name": "TestOrg",
            "phone": "123456",
            "address": "Somewhere",
            "admin_name": "admin",
            "email": "admin@test.com",
            "password": "secret123",
        }
        res = self.client.post(url, data, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertTrue(User.objects.first().is_admin)

    def test_signin(self):
        org = Organization.objects.create(name="Org", phone="111", address="Addr")
        User.objects.create_user(
            username="admin", email="a@a.com", password="secret123", organization=org
        )
        url = reverse("signin")
        res = self.client.post(url, {"email": "a@a.com", "password": "secret123"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("access", res.data)
