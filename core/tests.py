from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

from .models import ContactMessage

User = get_user_model()

# Create your tests here.

class ContactMessageModelTest(TestCase):

    def test_create_message(self):
        message = ContactMessage.objects.create(
            name='John Doe',
            email='john.doe@example.com',
            message='This is a test message.'
        )
        self.assertEqual(message.name, 'John Doe')
        self.assertEqual(message.email, 'john.doe@example.com')
        self.assertEqual(message.message, 'This is a test message.')
        self.assertFalse(message.is_read)

class ContactFormTest(TestCase):

    def test_contact_form_creates_message(self):
        response = self.client.post(reverse('contact'), {
            'name': 'Jane Doe',
            'email': 'jane.doe@example.com',
            'message': 'This is a test message.'
        })
        self.assertRedirects(response, reverse('contact_success'))  # Redirect after successful form submission
        self.assertEqual(ContactMessage.objects.count(), 1)


class MessagePermissionTest(TestCase):

   def setUp(self):
       self.user = User.objects.create_user(
           username='testuser',
            password='testpassword',
            is_staff=True
       )

       permission = Permission.objects.get(
           codename='view_contactmessage',
           content_type__app_label='core'
       )

       self.user.user_permissions.add(permission)

       self.message = ContactMessage.objects.create(
           name='Test',
           email="test@example.com",
           message='Test message'
        )

   def test_reader_can_view_dashboard(self):
       self.client.force_login(self.user)

       response = self.client.get(reverse('dashboard'))
       self.assertEqual(response.status_code, 200)

   def test_reader_cannot_delete_message(self):
       self.client.force_login(self.user)

       response = self.client.post(reverse('delete_message', args=[self.message.id]))
       self.assertEqual(response.status_code, 403)  # Forbidden
       self.assertTrue(ContactMessage.objects.filter(id=self.message.id).exists())


   def test_reader_cannot_change_message(self):
       self.client.force_login(self.user)

       response = self.client.post(reverse('toggle_message_read', args=[self.message.id]))

       self.assertEqual(response.status_code, 403)  # Forbidden
       self.message.refresh_from_db()
       self.assertFalse(self.message.is_read)  # Ensure the message is still unread



class MessageDeleteTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword',
            is_staff=True
        )
        permission = Permission.objects.get(
                    codename='delete_contactmessage',
                    content_type__app_label='core'
                )
        self.user.user_permissions.add(permission)

        self.message = ContactMessage.objects.create(
            name='Test',
            email="test@test.com",
            message='Test message'
        )

    def test_staff_can_delete_message(self):
        self.client.force_login(self.user)
        
        response = self.client.post(reverse('delete_message', args=[self.message.id]))

        self.assertRedirects(response, reverse('message_list'), fetch_redirect_response=False)

        self.assertFalse(ContactMessage.objects.filter(id=self.message.id).exists())