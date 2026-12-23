<template>
	<div class="min-h-screen bg-white text-ink-gray-8">
		<header class="border-b border-outline-gray-1">
			<div class="mx-auto flex max-w-6xl items-center gap-3 px-5 py-4 lg:px-8">
				<img :src="logo" alt="" class="h-10 w-auto" />
				<div>
					<p class="font-brand text-[22px] leading-none tracking-[-0.03em]">
						<span class="font-extrabold text-brand-ink">One</span
						><span class="font-medium text-brand">Compliance</span>
					</p>
					<p class="mt-1.5 text-sm text-ink-gray-6">
						Recurring compliance, automated<span class="hidden sm:inline">
							· by Zoul Technologies</span
						>
					</p>
				</div>
			</div>
		</header>

		<main
			class="mx-auto grid max-w-6xl gap-10 px-5 pb-28 pt-8 lg:grid-cols-[minmax(0,1fr)_420px] lg:gap-16 lg:px-8 lg:pb-16 lg:pt-14"
		>
			<ProductOverview />
			<div id="enquiry" ref="formSection" class="scroll-mt-4">
				<EnquiryForm class="lg:sticky lg:top-8" />
			</div>
		</main>

		<footer class="border-t border-outline-gray-1">
			<p class="mx-auto max-w-6xl px-5 py-6 text-sm text-ink-gray-6 lg:px-8">
				Zoul Technologies Private Limited ·
				<a class="text-brand underline underline-offset-2" href="mailto:sales@zoul.one"
					>sales@zoul.one</a
				>
			</p>
		</footer>

		<!-- On a phone the form is below the overview, so keep a way to reach it on screen -->
		<div
			v-show="!formVisible"
			class="fixed inset-x-0 bottom-0 border-t border-outline-gray-1 bg-white px-5 pb-[max(0.75rem,env(safe-area-inset-bottom))] pt-3 lg:hidden"
		>
			<a
				href="#enquiry"
				class="flex h-12 items-center justify-center rounded-[10px] bg-brand text-lg font-medium text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
			>
				Request a call
			</a>
		</div>
	</div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from "vue";
import EnquiryForm from "./components/EnquiryForm.vue";
import ProductOverview from "./components/ProductOverview.vue";
import logo from "./assets/logo.svg";

const formSection = ref(null);
const formVisible = ref(false);
let observer;

onMounted(() => {
	observer = new IntersectionObserver(([entry]) => {
		// also hidden below the form, where the button would point back up
		formVisible.value = entry.isIntersecting || entry.boundingClientRect.top < 0;
	});
	observer.observe(formSection.value);
});

onBeforeUnmount(() => observer?.disconnect());
</script>
