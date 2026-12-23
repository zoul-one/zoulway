frappe.ui.form.on("One Compliance Enquiry Settings", {
	async refresh(frm) {
		const { url, svg } = await frappe.xcall("zoulway.enquiry.get_enquiry_qr");
		const wrapper = frm.get_field("qr_html").$wrapper;

		wrapper.html(`
			<div class="qr-code" style="max-width: 260px">${svg}</div>
			<p><a href="${encodeURI(url)}" target="_blank">${frappe.utils.escape_html(url)}</a></p>
		`);

		// The SVG has a fixed size. Without a viewBox, scaling it down would crop the code.
		const $svg = wrapper.find("svg");
		$svg[0].setAttribute("viewBox", `0 0 ${$svg.attr("width")} ${$svg.attr("height")}`);
		$svg.css({ width: "100%", height: "auto" });

		frm.clear_custom_buttons();
		frm.add_custom_button(__("Open Form"), () => window.open(url, "_blank"));
		frm.add_custom_button(__("Download QR"), () => download_png(svg));
	},
});

// Printers and design tools handle PNG more reliably than SVG.
function download_png(svg) {
	const size = 1200;
	const image = new Image();
	image.onload = () => {
		const canvas = document.createElement("canvas");
		canvas.width = canvas.height = size;
		const context = canvas.getContext("2d");
		context.imageSmoothingEnabled = false;
		context.drawImage(image, 0, 0, size, size);

		const link = document.createElement("a");
		link.download = "one-compliance-qr.png";
		link.href = canvas.toDataURL("image/png");
		link.click();
	};
	image.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}
