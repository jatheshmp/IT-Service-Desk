from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from rest_framework.test import APITestCase
from accounts.models import User
from desk import services as svc


class ApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def login(self, username, password):
        r = self.client.post("/api/auth/login/", {"username": username, "password": password}, format="json")
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + r.data["token"])
        return r.data

    def test_priority_matrix(self):
        self.assertEqual(svc.priority_for(1, 1), "P1")
        self.assertEqual(svc.priority_for(3, 3), "P4")

    def test_auth_and_rbac(self):
        self.assertEqual(self.client.get("/api/tickets/").status_code, 401)
        bad = self.client.post("/api/auth/login/", {"username": "user", "password": "x"}, format="json")
        self.assertEqual(bad.status_code, 400)
        self.login("user", "user123")
        self.assertEqual(self.client.get("/api/users/").status_code, 403)
        self.assertEqual(self.client.get("/api/tickets/export/").status_code, 403)

    def test_full_flow(self):
        self.login("user", "user123")
        r = self.client.post("/api/tickets/", {"title": "Printer jam", "description": "Paper stuck", "type": "Incident",
                             "category": "Hardware", "impact": "2", "urgency": "2",
                             "attachment": SimpleUploadedFile("log.txt", b"hello")}, format="multipart")
        self.assertEqual(r.status_code, 201, r.data)
        tid = r.data["id"]
        self.assertEqual((r.data["status"], r.data["priority"], len(r.data["attachments"])), ("Assigned", "P3", 1))
        self.assertEqual(self.client.get("/api/kb/suggest/?title=printer").data[0]["title"], "Printer is offline or not printing")
        self.assertEqual(self.client.get(f"/api/attachments/{r.data['attachments'][0]['id']}/").status_code, 200)

        self.login("agent1", "agent123")
        self.client.post(f"/api/tickets/{tid}/comments/", {"body": "secret note", "is_internal": True}, format="json")
        self.assertEqual(self.client.post(f"/api/tickets/{tid}/update/", {"status": "Closed"}, format="json").status_code, 400)
        r = self.client.post(f"/api/tickets/{tid}/update/", {"status": "Resolved"}, format="json")
        self.assertEqual(r.data["status"], "Resolved")
        self.assertEqual(self.client.get("/api/tickets/export/").status_code, 200)

        self.login("user", "user123")
        self.assertEqual(self.client.get(f"/api/tickets/{tid}/").data["comments"], [])  # internal note hidden

    def test_isolation(self):
        User.objects.create_user("other", password="pw12345")
        self.login("other", "pw12345")
        self.assertEqual(self.client.get("/api/tickets/1/").status_code, 404)
        self.assertEqual(self.client.get("/api/tickets/").data, [])
