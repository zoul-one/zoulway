const FALLBACK_ERROR = "Your details were not sent. Check your connection and try again.";

export async function submitEnquiry(enquiry) {
	let response;
	try {
		response = await fetch("/api/method/zoulway.enquiry.submit_enquiry", {
			method: "POST",
			headers: {
				Accept: "application/json",
				"Content-Type": "application/json",
				"X-Frappe-CSRF-Token": window.csrf_token || "",
			},
			body: JSON.stringify(enquiry),
		});
	} catch {
		throw new Error(FALLBACK_ERROR);
	}

	if (!response.ok) {
		const body = await response.json().catch(() => ({}));
		throw new Error(getServerMessage(body) || FALLBACK_ERROR);
	}
}

// Frappe sends messages as a JSON list of JSON strings
function getServerMessage(body) {
	try {
		const [first] = JSON.parse(body._server_messages);
		const html = JSON.parse(first).message;
		return new DOMParser().parseFromString(html, "text/html").body.textContent;
	} catch {
		return "";
	}
}
