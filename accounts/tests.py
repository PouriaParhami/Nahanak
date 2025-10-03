
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import StoredAccount, SecretViewLog, AccountCategory

User = get_user_model()

class AccountsTests(TestCase):
	def setUp(self):
		self.client = Client()
		self.user = User.objects.create_user(
			username="testuser",
			password="Hj#$pass123",
			email="test@example.com",
			first_name="Test",
			last_name="User",
			company_name="TestCo",
			department="IT",
			job_title="Engineer",
			phone_mobile="1234567890",
			phone_internal="100"
		)
		self.account = StoredAccount.objects.create(
			owner=self.user,
			category=AccountCategory.EMAIL,
			label="Company Gmail",
			username="user@example.com",
			address="gmail.com",
			secret="supersecret",
			description="Test account"
		)
		self.client.login(username="testuser", password="Hj#$pass123")

	def test_user_registration(self):
		response = self.client.post(reverse("register"), {
			"username": "newuser",
			"email": "new@example.com",
			"password1": "Hj#$pass123",
			"password2": "Hj#$pass123"
		})
		self.assertEqual(response.status_code, 302)
		self.assertTrue(User.objects.filter(username="newuser").exists())

	def test_login(self):
		response = self.client.post(reverse("login"), {
			"username": "testuser",
			"password": "Hj#$pass123"
		})
		self.assertIn(response.status_code, [200, 302])

	def test_profile_update(self):
		response = self.client.post(reverse("profile"), {
			"first_name": "Updated",
			"last_name": "User",
			"company_name": "NewCo",
			"department": "HR",
			"job_title": "Manager",
			"email": "test@example.com",
			"phone_mobile": "9876543210",
			"phone_internal": "101"
		})
		self.assertEqual(response.status_code, 302)
		self.user.refresh_from_db()
		self.assertEqual(self.user.first_name, "Updated")
		self.assertEqual(self.user.company_name, "NewCo")

	def test_account_create(self):
		response = self.client.post(reverse("account_create"), {
			"category": AccountCategory.WEBSITE,
			"label": "My Site",
			"username": "siteuser",
			"address": "mysite.com",
			"secret": "sitepass",
			"description": "Website account"
		})
		self.assertEqual(response.status_code, 302)
		self.assertTrue(StoredAccount.objects.filter(label="My Site").exists())

	def test_account_edit(self):
		url = reverse("account_edit", args=[self.account.pk])
		response = self.client.post(url, {
			"category": AccountCategory.EMAIL,
			"label": "Updated Gmail",
			"username": "user@example.com",
			"address": "gmail.com",
			"secret": "newsecret",
			"description": "Updated description"
		})
		self.assertEqual(response.status_code, 302)
		self.account.refresh_from_db()
		self.assertEqual(self.account.label, "Updated Gmail")

	def test_account_delete(self):
		url = reverse("account_delete", args=[self.account.pk])
		response = self.client.post(url)
		self.assertEqual(response.status_code, 302)
		self.assertFalse(StoredAccount.objects.filter(pk=self.account.pk).exists())

	def test_secret_view_log(self):
		url = reverse("account_view", args=[self.account.pk])
		response = self.client.post(url)
		self.assertEqual(response.status_code, 200)
		self.assertTrue(SecretViewLog.objects.filter(user=self.user, account=self.account).exists())
