from datetime import datetime, time

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, getdate, nowdate

from zoulway.enquiry import LEAD_SOURCE, SETTINGS, submit_enquiry

ASSIGNEE = "enquiry-sales@example.com"


class TestEnquiry(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		if not frappe.db.exists("DocType", "CRM Lead"):
			cls.skipTest(cls, "Frappe CRM is not installed")

	def setUp(self):
		if not frappe.db.exists("User", ASSIGNEE):
			frappe.get_doc(
				{
					"doctype": "User",
					"email": ASSIGNEE,
					"first_name": "Enquiry Sales",
					"send_welcome_email": 0,
					"roles": [{"role": "Sales User"}],
				}
			).insert(ignore_permissions=True)
		self.set_assignee(None)
		frappe.set_user("Guest")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def set_assignee(self, user):
		frappe.db.set_single_value(SETTINGS, "assign_to", user)

	def get_lead_and_tasks(self, phone):
		lead = frappe.get_last_doc("CRM Lead", {"mobile_no": phone})
		tasks = frappe.get_all(
			"CRM Task",
			filters={"reference_doctype": "CRM Lead", "reference_docname": lead.name},
			fields=["*"],
			order_by="name asc",
		)
		return lead, tasks

	def get_lead_and_task(self, phone):
		lead, tasks = self.get_lead_and_tasks(phone)
		self.assertEqual(len(tasks), 1)
		return lead, tasks[0]

	def test_full_enquiry_creates_lead_and_two_tasks(self):
		call_date, demo_date = add_days(nowdate(), 3), add_days(nowdate(), 7)
		submit_enquiry(
			full_name="Ravi Kumar Menon",
			phone="+91 98765 43210",
			whatsapp_number="+91 98765 43211",
			email="ravi@example.com",
			organization="Menon & Co",
			first_call_date=call_date,
			demo_expected_date=demo_date,
		)
		lead, tasks = self.get_lead_and_tasks("+91 98765 43210")

		self.assertEqual((lead.first_name, lead.last_name), ("Ravi", "Kumar Menon"))
		self.assertEqual(lead.whatsapp_number, "+91 98765 43211")
		self.assertEqual(lead.email, "ravi@example.com")
		self.assertEqual(lead.source, LEAD_SOURCE)
		self.assertEqual(lead.first_call_date, getdate(call_date))
		self.assertEqual(lead.demo_expected_date, getdate(demo_date))
		self.assertEqual([t.title for t in tasks], ["First call: Ravi Kumar Menon", "Demo: Ravi Kumar Menon"])
		self.assertEqual([t.status for t in tasks], ["Todo", "Todo"])
		self.assertEqual(
			[t.due_date for t in tasks],
			[datetime.combine(getdate(date), time(18, 0)) for date in (call_date, demo_date)],
		)

	def test_name_and_phone_are_enough(self):
		submit_enquiry(full_name="Asha", phone="9876500001")
		lead, task = self.get_lead_and_task("9876500001")

		self.assertFalse(lead.lead_owner)
		self.assertFalse(task.assigned_to)
		self.assertEqual(task.due_date.date(), getdate(add_days(nowdate(), 1)))

	def test_enquiry_is_assigned(self):
		self.set_assignee(ASSIGNEE)
		submit_enquiry(full_name="Asha", phone="9876500002", demo_expected_date=add_days(nowdate(), 7))
		lead, tasks = self.get_lead_and_tasks("9876500002")

		self.assertEqual(lead.lead_owner, ASSIGNEE)
		self.assertEqual(len(tasks), 2)
		for task in tasks:
			self.assertEqual(task.assigned_to, ASSIGNEE)
			self.assertTrue(
				frappe.db.exists(
					"ToDo",
					{"reference_type": "CRM Task", "reference_name": task.name, "allocated_to": ASSIGNEE},
				)
			)

	def test_disabled_assignee_does_not_lose_the_lead(self):
		self.set_assignee(ASSIGNEE)
		frappe.db.set_value("User", ASSIGNEE, "enabled", 0)
		submit_enquiry(full_name="Asha", phone="9876500003")
		lead, _task = self.get_lead_and_task("9876500003")
		self.assertFalse(lead.lead_owner)

	def test_invalid_input_is_rejected(self):
		valid = {"full_name": "Asha", "phone": "9876500004"}
		for invalid in (
			{"full_name": "  "},
			{"phone": ""},
			{"phone": "12345"},
			{"phone": "call me maybe"},
			{"whatsapp_number": "abc"},
			{"email": "not-an-email"},
			{"first_call_date": add_days(nowdate(), -1)},
			{"demo_expected_date": "31-31-2026"},
			{"organization": "x" * 141},
		):
			with self.subTest(invalid), self.assertRaises(frappe.ValidationError):
				submit_enquiry(**{**valid, **invalid})
		self.assertFalse(frappe.db.exists("CRM Lead", {"mobile_no": "9876500004"}))

	def test_html_is_escaped_in_task(self):
		submit_enquiry(full_name="Asha", phone="9876500005", organization="<img src=x onerror=alert(1)>")
		_lead, task = self.get_lead_and_task("9876500005")
		self.assertNotIn("<img", task.description)

	def test_bot_submission_is_ignored(self):
		submit_enquiry(full_name="Bot", phone="9876500006", website="https://spam.example")
		self.assertFalse(frappe.db.exists("CRM Lead", {"mobile_no": "9876500006"}))
