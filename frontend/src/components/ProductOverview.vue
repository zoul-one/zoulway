<template>
	<section>
		<h1
			class="text-balance text-[1.75rem] font-bold leading-[1.2] tracking-[-0.02em] font-brand text-brand-ink lg:text-[2.5rem] lg:leading-[1.15]"
		>
			One system for a CA, CS or tax practice to run its compliance work
		</h1>
		<p class="mt-4 max-w-[60ch] text-lg leading-relaxed text-ink-gray-7">
			It covers clients, recurring filings, task assignment, time tracking, reminders,
			billing and proposals.
		</p>

		<figure class="mt-7">
			<div
				class="overflow-hidden rounded-[10px] border border-outline-gray-2 bg-white p-1.5"
			>
				<img
					:src="dashboard"
					width="1227"
					height="402"
					class="h-auto w-full"
					alt="Director dashboard showing client count, open projects, active agreements, overdue tasks, bills and payments"
				/>
			</div>
			<figcaption class="mt-2 text-sm text-ink-gray-6">
				Director dashboard, shown with sample data
			</figcaption>
		</figure>

		<h2 class="mt-9 text-xl font-semibold font-brand text-brand-ink">What it does</h2>
		<ul class="mt-2 divide-y divide-outline-gray-1">
			<li v-for="feature in features" :key="feature.title" class="flex gap-4 py-4">
				<span
					class="flex size-9 shrink-0 items-center justify-center rounded-[10px] bg-brand-tint text-brand"
				>
					<span :class="feature.icon" class="size-5" aria-hidden="true" />
				</span>
				<div>
					<h3 class="text-[15px] font-semibold text-ink-gray-9">{{ feature.title }}</h3>
					<p class="mt-1 max-w-[60ch] text-[15px] leading-relaxed text-ink-gray-7">
						{{ feature.description }}
					</p>
				</div>
			</li>
		</ul>
	</section>
</template>

<script setup>
import dashboard from "../assets/dashboard.webp";

const features = [
	{
		icon: "lucide-layout-dashboard",
		title: "Dashboards for every role",
		description:
			"Directors see firm-wide numbers and overdue work. Executives see their own day, hours and tasks.",
	},
	{
		icon: "lucide-repeat",
		title: "Recurring filings",
		description:
			"Project templates create the projects and tasks for repeat filings automatically.",
	},
	{
		icon: "lucide-bell",
		title: "Reminders and overdue alerts",
		description:
			"Staff are told when work is assigned and one day before it is due. Directors hear about overdue tasks.",
	},
	{
		icon: "lucide-timer",
		title: "Task timer and timesheets",
		description:
			"Start a timer on a task and the time goes into the timesheet, so you know which work can be billed.",
	},
	{
		icon: "lucide-receipt-text",
		title: "Invoicing with reimbursements",
		description:
			"Government fees and stamp duty paid for a client are tracked, so they are recovered.",
	},
	{
		icon: "lucide-file-signature",
		title: "Proposals",
		description:
			"Engagement letters hold the scope, phases, fees, team and terms in one document to print or email.",
	},
];
</script>
