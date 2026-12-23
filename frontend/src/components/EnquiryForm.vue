<template>
	<section
		class="enquiry-form rounded-[14px] border border-outline-gray-2 bg-white p-5 shadow-sm sm:p-7"
	>
		<div
			v-if="submitted"
			ref="successMessage"
			tabindex="-1"
			class="outline-none"
			role="status"
		>
			<span
				class="flex size-11 items-center justify-center rounded-full bg-brand text-white"
			>
				<span class="lucide-check size-6" aria-hidden="true" />
			</span>
			<h2 class="mt-5 text-2xl font-semibold text-brand-dark">
				Thank you, {{ submitted.full_name }}
			</h2>
			<p class="mt-2 text-base leading-relaxed text-ink-gray-7">
				We have your details and will call you on
				<span class="whitespace-nowrap">{{ submitted.phone }}</span
				>.
			</p>
			<dl
				v-if="submitted.first_call_date || submitted.demo_expected_date"
				class="mt-5 space-y-3 rounded-[10px] bg-brand-tint p-4 text-base"
			>
				<div v-if="submitted.first_call_date" class="flex justify-between gap-4">
					<dt class="text-ink-gray-7">First call</dt>
					<dd class="font-medium text-ink-gray-9">
						{{ formatDate(submitted.first_call_date) }}
					</dd>
				</div>
				<div v-if="submitted.demo_expected_date" class="flex justify-between gap-4">
					<dt class="text-ink-gray-7">Demo</dt>
					<dd class="font-medium text-ink-gray-9">
						{{ formatDate(submitted.demo_expected_date) }}
					</dd>
				</div>
			</dl>
			<Button
				class="mt-6"
				size="lg"
				variant="outline"
				label="Send another enquiry"
				@click="reset"
			/>
		</div>

		<form v-else novalidate @submit.prevent="submit">
			<h2 class="text-2xl font-semibold text-brand-dark">Request a call</h2>
			<p class="mt-2 text-base leading-relaxed text-ink-gray-7">
				Only your name and phone number are needed.
			</p>

			<div class="mt-6 space-y-5">
				<FormControl
					v-model="form.full_name"
					label="Name"
					required
					size="lg"
					variant="outline"
					name="full_name"
					autocomplete="name"
					maxlength="140"
					:error="errors.full_name"
				/>
				<FormControl
					v-model="form.phone"
					type="tel"
					label="Phone"
					required
					size="lg"
					variant="outline"
					name="phone"
					autocomplete="tel"
					maxlength="20"
					:error="errors.phone"
				/>
				<div>
					<FormControl
						v-if="!sameAsPhone"
						v-model="form.whatsapp_number"
						type="tel"
						label="WhatsApp"
						size="lg"
						variant="outline"
						name="whatsapp_number"
						maxlength="20"
						:error="errors.whatsapp_number"
					/>
					<Checkbox
						v-model="sameAsPhone"
						size="md"
						:class="{ 'mt-2.5': !sameAsPhone }"
						:label="
							sameAsPhone ? 'WhatsApp is my phone number' : 'Same as my phone number'
						"
					/>
				</div>
				<FormControl
					v-model="form.email"
					type="email"
					label="Email"
					size="lg"
					variant="outline"
					name="email"
					autocomplete="email"
					maxlength="140"
					:error="errors.email"
				/>
				<FormControl
					v-model="form.organization"
					label="Organization"
					size="lg"
					variant="outline"
					name="organization"
					autocomplete="organization"
					maxlength="140"
					:error="errors.organization"
				/>
				<div class="grid gap-5 sm:grid-cols-2">
					<DatePicker
						v-for="date in dateFields"
						:key="date.name"
						v-model="form[date.name]"
						:label="date.label"
						:min="today"
						:error="errors[date.name]"
						:typeable="false"
						format="DD MMM YYYY"
						placeholder="Select date"
						size="lg"
						variant="outline"
						clearable
					/>
				</div>
			</div>

			<!-- Hidden from people. Bots fill it, and the server then ignores the submission. -->
			<div class="absolute -left-[9999px]" aria-hidden="true">
				<input v-model="form.website" name="website" tabindex="-1" autocomplete="off" />
			</div>

			<ErrorMessage class="mt-5" :message="serverError" />

			<Button
				type="submit"
				size="lg"
				variant="solid"
				class="mt-6 !h-12 w-full !bg-brand !text-lg !text-white hover:!bg-brand-dark"
				label="Request a call"
				:loading="loading"
				loading-text="Sending"
			/>
			<p class="mt-3 text-center text-sm text-ink-gray-6">
				Your details go to the Zoul Technologies sales team.
			</p>
		</form>
	</section>
</template>

<script setup>
import { nextTick, reactive, ref } from "vue";
import { Button, Checkbox, DatePicker, ErrorMessage, FormControl } from "frappe-ui";
import { submitEnquiry } from "../api";
import { validateEnquiry } from "../validate";

const emptyForm = () => ({
	full_name: "",
	phone: "",
	whatsapp_number: "",
	email: "",
	organization: "",
	first_call_date: "",
	demo_expected_date: "",
	website: "",
});

const dateFields = [
	{ name: "first_call_date", label: "Date for first call" },
	{ name: "demo_expected_date", label: "Date for demo" },
];

const today = window.today;
const form = reactive(emptyForm());
const errors = ref({});
const sameAsPhone = ref(false);
const loading = ref(false);
const serverError = ref("");
const submitted = ref(null);
const successMessage = ref(null);

async function submit() {
	if (loading.value) return;

	const enquiry = {
		...form,
		whatsapp_number: sameAsPhone.value ? form.phone : form.whatsapp_number,
	};
	serverError.value = "";
	errors.value = validateEnquiry(enquiry, sameAsPhone.value);

	const [firstInvalid] = Object.keys(errors.value);
	if (firstInvalid) {
		document.querySelector(`.enquiry-form [name="${firstInvalid}"]`)?.focus();
		return;
	}

	loading.value = true;
	try {
		await submitEnquiry(enquiry);
		submitted.value = enquiry;
		await nextTick();
		successMessage.value?.focus();
	} catch (error) {
		serverError.value = error.message;
	} finally {
		loading.value = false;
	}
}

function reset() {
	Object.assign(form, emptyForm());
	errors.value = {};
	sameAsPhone.value = false;
	submitted.value = null;
}

function formatDate(value) {
	return new Date(`${value}T00:00:00`).toLocaleDateString("en-IN", {
		weekday: "short",
		day: "numeric",
		month: "short",
		year: "numeric",
	});
}
</script>
