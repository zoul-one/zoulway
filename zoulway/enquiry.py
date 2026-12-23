"""One Compliance enquiry form, opened by the audience from a QR code.

Each submission creates a CRM Lead and a CRM Task for the first call,
plus a second CRM Task for the demo when a demo date is given.
"""

import io
import re
from datetime import datetime, time

import frappe
from frappe import _
from frappe.desk.form.assign_to import _add as assign
from frappe.rate_limiter import rate_limit
from frappe.utils import add_days, escape_html, formatdate, get_url, getdate, nowdate, validate_email_address

ENQUIRY_ROUTE = "one-compliance"
LEAD_SOURCE = "One Compliance QR"
SETTINGS = "One Compliance Enquiry Settings"
TASK_DUE_TIME = time(18, 0)
MAX_LENGTH = 140


# People at one event usually share a single Wi-Fi IP, so the limit is per hour and generous.
@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=200, seconds=60 * 60)
def submit_enquiry(
	full_name: str,
	phone: str,
	whatsapp_number: str | None = None,
	email: str | None = None,
	organization: str | None = None,
	first_call_date: str | None = None,
	demo_expected_date: str | None = None,
	website: str | None = None,
):
	# "website" is hidden from people. Only bots fill it.
	if website:
		return {"success": True}

	if not frappe.db.exists("DocType", "CRM Lead"):
		frappe.throw(_("Enquiries are not available right now."))

	enquiry = frappe._dict(
		full_name=clean_text(full_name, _("Name"), required=True),
		phone=clean_phone(phone, _("Phone"), required=True),
		whatsapp_number=clean_phone(whatsapp_number, _("WhatsApp")),
		email=clean_email(email),
		organization=clean_text(organization, _("Organization")),
		first_call_date=clean_date(first_call_date, _("First call date")),
		demo_expected_date=clean_date(demo_expected_date, _("Demo date")),
	)

	assignee = get_assignee()
	lead = create_lead(enquiry, assignee)
	create_tasks(enquiry, lead, assignee)

	return {"success": True}


def create_lead(enquiry, assignee=None):
	first_name, _separator, last_name = enquiry.full_name.partition(" ")
	lead = frappe.new_doc("CRM Lead")
	lead.update(
		{
			"first_name": first_name,
			"last_name": last_name.strip() or None,
			"mobile_no": enquiry.phone,
			"whatsapp_number": enquiry.whatsapp_number,
			"email": enquiry.email,
			"organization": enquiry.organization,
			"first_call_date": enquiry.first_call_date,
			"demo_expected_date": enquiry.demo_expected_date,
			"source": get_lead_source(),
			"lead_owner": assignee,
		}
	)
	return lead.insert(ignore_permissions=True)


def create_tasks(enquiry, lead, assignee=None):
	# Every enquiry needs a first call. Without a preferred date, it is due the next day.
	call_date = enquiry.first_call_date or getdate(add_days(nowdate(), 1))
	create_task(_("First call: {0}"), call_date, enquiry, lead, assignee)

	if enquiry.demo_expected_date:
		create_task(_("Demo: {0}"), enquiry.demo_expected_date, enquiry, lead, assignee)


def create_task(title, date, enquiry, lead, assignee=None):
	task = frappe.new_doc("CRM Task")
	task.update(
		{
			"title": title.format(enquiry.full_name)[:MAX_LENGTH],
			"status": "Todo",
			"priority": "High",
			"start_date": date,
			"due_date": datetime.combine(date, TASK_DUE_TIME),
			"description": get_task_description(enquiry),
			"reference_doctype": "CRM Lead",
			"reference_docname": lead.name,
		}
	)
	task.insert(ignore_permissions=True)

	# CRM Task checks the current user's permission when it assigns, and that user is Guest here.
	if assignee:
		assign(
			{
				"assign_to": [assignee],
				"doctype": "CRM Task",
				"name": task.name,
				"description": task.title,
			},
			ignore_permissions=True,
		)
	return task


def get_task_description(enquiry):
	rows = [
		(_("Name"), enquiry.full_name),
		(_("Phone"), enquiry.phone),
		(_("WhatsApp"), enquiry.whatsapp_number),
		(_("Email"), enquiry.email),
		(_("Organization"), enquiry.organization),
		(_("Available for first call"), formatdate(enquiry.first_call_date)),
		(_("Expected demo date"), formatdate(enquiry.demo_expected_date)),
	]
	return "".join(f"<p><b>{label}:</b> {escape_html(value)}</p>" for label, value in rows if value)


def get_assignee():
	"""User who receives the lead and the tasks, if one is set and still active."""
	user = frappe.db.get_single_value(SETTINGS, "assign_to")
	return user if user and frappe.db.get_value("User", user, "enabled") else None


def get_lead_source():
	if not frappe.db.exists("CRM Lead Source", LEAD_SOURCE):
		frappe.get_doc({"doctype": "CRM Lead Source", "source_name": LEAD_SOURCE}).insert(
			ignore_permissions=True, ignore_if_duplicate=True
		)
	return LEAD_SOURCE


def clean_text(value, label, required=False):
	value = " ".join((value or "").split())
	if required and not value:
		frappe.throw(_("{0} is required").format(label), frappe.MandatoryError)
	if len(value) > MAX_LENGTH:
		frappe.throw(_("{0} is too long").format(label))
	return value or None


def clean_phone(value, label, required=False):
	value = clean_text(value, label, required)
	if not value:
		return None
	digits = re.sub(r"\D", "", value)
	if not re.fullmatch(r"\+?[\d\s().-]{7,20}", value, re.ASCII) or not 7 <= len(digits) <= 15:
		frappe.throw(_("{0} is not a valid number").format(label))
	return value


def clean_email(value):
	value = clean_text(value, _("Email"))
	if value and not validate_email_address(value):
		frappe.throw(_("Email is not valid"))
	return value


def clean_date(value, label):
	if not value:
		return None
	try:
		date = getdate(value)
	except Exception:
		date = None
	if not date:
		frappe.throw(_("{0} is not valid").format(label))
	if date < getdate():
		frappe.throw(_("{0} cannot be in the past").format(label))
	return date


@frappe.whitelist()
def get_enquiry_qr():
	"""QR code (SVG) that opens the enquiry form. Shown in One Compliance Enquiry Settings."""
	import pyqrcode

	frappe.has_permission(SETTINGS, "read", throw=True)

	url = get_url(f"/{ENQUIRY_ROUTE}")
	stream = io.BytesIO()
	pyqrcode.create(url, error="M").svg(stream, scale=8, quiet_zone=4, background="white", xmldecl=False)
	return {"url": url, "svg": stream.getvalue().decode()}
