import frappe
from frappe.utils import nowdate

no_cache = 1


def get_context(context):
	csrf_token = frappe.sessions.get_csrf_token()
	# page renders are GET requests, which are not committed automatically
	frappe.db.commit()  # nosemgrep

	context.boot = {"csrf_token": csrf_token, "today": nowdate()}
	return context
