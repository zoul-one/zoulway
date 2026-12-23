def get_crm_lead_custom_fields():
	"""
	Method to get custom fields for CRM Lead doctype
	"""
	return {
		"CRM Lead": [
			{
				"fieldname": "whatsapp_number",
				"fieldtype": "Data",
				"label": "WhatsApp Number",
				"options": "Phone",
				"insert_after": "mobile_no",
			},
			{
				"fieldname": "first_call_date",
				"fieldtype": "Date",
				"label": "Available Date for First Call",
				"insert_after": "whatsapp_number",
			},
			{
				"fieldname": "demo_expected_date",
				"fieldtype": "Date",
				"label": "Expected Demo Date",
				"insert_after": "first_call_date",
			},
		]
	}
