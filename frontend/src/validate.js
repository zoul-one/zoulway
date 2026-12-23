// Same rules as zoulway/enquiry.py, which has the final say.
const PHONE = /^\+?[\d\s().-]{7,20}$/;
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function isPhone(value) {
	const digits = value.replace(/\D/g, "").length;
	return PHONE.test(value.trim()) && digits >= 7 && digits <= 15;
}

// Keys are in the order of the form, so the first one is the first invalid field.
export function validateEnquiry(enquiry, whatsappSameAsPhone = false) {
	const errors = {};

	if (!enquiry.full_name.trim()) errors.full_name = "Enter your name";

	if (!enquiry.phone.trim()) errors.phone = "Enter your phone number";
	else if (!isPhone(enquiry.phone)) errors.phone = "Enter a valid phone number";

	if (
		!whatsappSameAsPhone &&
		enquiry.whatsapp_number.trim() &&
		!isPhone(enquiry.whatsapp_number)
	) {
		errors.whatsapp_number = "Enter a valid WhatsApp number";
	}

	if (enquiry.email.trim() && !EMAIL.test(enquiry.email.trim())) {
		errors.email = "Enter a valid email address";
	}

	return errors;
}
