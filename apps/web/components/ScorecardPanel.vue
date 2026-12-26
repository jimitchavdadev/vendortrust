<script setup lang="ts">
import { ref } from 'vue';

defineProps<{
  selected: any;
}>();

const emit = defineEmits<{
  addDelivery: [payload: { po_reference: string; days_late: number; units_received: number; units_defective: number }];
  addPrice: [payload: { item_sku: string; unit_price: number; baseline_price: number }];
  addAction: [payload: { title: string; severity: string }];
  reviewAction: [id: number, status: string];
}>();

const poRef = ref('PO-999');
const daysLate = ref(0);
const unitsReceived = ref(100);
const unitsDefective = ref(0);
const itemSku = ref('SKU-100');
const unitPrice = ref(10.5);
const baselinePrice = ref(10.0);
const actionTitle = ref('');
const actionSeverity = ref('HIGH');

function submitDelivery() {
  emit('addDelivery', {
    po_reference: poRef.value,
    days_late: Number(daysLate.value),
    units_received: Number(unitsReceived.value),
    units_defective: Number(unitsDefective.value),
  });
}

function submitPrice() {
  emit('addPrice', {
    item_sku: itemSku.value,
    unit_price: Number(unitPrice.value),
    baseline_price: Number(baselinePrice.value),
  });
}

function submitAction() {
  if (!actionTitle.value.trim()) return;
  emit('addAction', { title: actionTitle.value, severity: actionSeverity.value });
  actionTitle.value = '';
}
</script>

<template>
  <section class="lg:col-span-2 space-y-6">
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
      <div class="rounded-xl bg-white border border-slate-200 p-4">
        <p class="text-xs text-slate-500">Reliability</p>
        <p class="text-2xl font-semibold text-indigo-700">{{ selected.metrics.reliability_score }}</p>
      </div>
      <div class="rounded-xl bg-white border border-slate-200 p-4">
        <p class="text-xs text-slate-500">On-Time Rate</p>
        <p class="text-2xl font-semibold">{{ selected.metrics.on_time_rate }}%</p>
      </div>
      <div class="rounded-xl bg-white border border-slate-200 p-4">
        <p class="text-xs text-slate-500">Defect Rate</p>
        <p class="text-2xl font-semibold">{{ selected.metrics.defect_rate_pct }}%</p>
      </div>
      <div class="rounded-xl bg-white border border-slate-200 p-4">
        <p class="text-xs text-slate-500">ML Risk Prob</p>
        <p class="text-2xl font-semibold">{{ selected.metrics.risk_probability }}</p>
      </div>
    </div>

    <form class="rounded-xl bg-white border border-slate-200 p-4 grid grid-cols-2 sm:grid-cols-5 gap-2" @submit.prevent="submitDelivery">
      <input v-model="poRef" placeholder="PO Ref" class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
      <input v-model.number="daysLate" type="number" min="0" placeholder="Days Late" class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
      <input v-model.number="unitsReceived" type="number" min="1" placeholder="Units" class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
      <input v-model.number="unitsDefective" type="number" min="0" placeholder="Defects" class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
      <button type="submit" class="rounded bg-indigo-700 text-white text-sm font-medium px-3 py-1.5">Log Delivery</button>
    </form>

    <form class="rounded-xl bg-white border border-slate-200 p-4 grid grid-cols-2 sm:grid-cols-4 gap-2" @submit.prevent="submitPrice">
      <input v-model="itemSku" placeholder="Item SKU" required class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
      <input v-model.number="unitPrice" type="number" step="0.01" min="0.01" placeholder="Unit Price" required class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
      <input v-model.number="baselinePrice" type="number" step="0.01" min="0.01" placeholder="Baseline" required class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
      <button type="submit" class="rounded bg-slate-800 text-white text-sm font-medium px-3 py-1.5">Log Price</button>
    </form>

    <div class="rounded-xl bg-white border border-slate-200 p-4 space-y-3">
      <h3 class="font-semibold text-sm">Corrective Actions</h3>
      <form class="flex flex-wrap gap-2" @submit.prevent="submitAction">
        <input v-model="actionTitle" placeholder="New corrective action..." class="min-w-0 flex-1 rounded border border-slate-300 px-3 py-1.5 text-sm" />
        <select v-model="actionSeverity" class="rounded border border-slate-300 px-2 py-1.5 text-sm">
          <option value="LOW">LOW</option>
          <option value="MEDIUM">MEDIUM</option>
          <option value="HIGH">HIGH</option>
          <option value="CRITICAL">CRITICAL</option>
        </select>
        <button type="submit" class="rounded bg-slate-900 text-white px-3 py-1.5 text-sm">Open CAPA</button>
      </form>
      <ul class="divide-y divide-slate-100 text-sm">
        <li v-for="a in selected.actions" :key="a.id" class="py-2 flex items-center justify-between gap-2">
          <span>{{ a.title }} <span class="font-mono text-xs text-slate-500">({{ a.severity }} · {{ a.status }})</span></span>
          <div class="flex gap-2">
            <button v-if="a.status === 'OPEN'" class="rounded bg-emerald-700 text-white px-2 py-1 text-xs" @click="emit('reviewAction', a.id, 'VERIFIED')">Verify</button>
            <button v-if="a.status === 'VERIFIED'" class="rounded bg-slate-700 text-white px-2 py-1 text-xs" @click="emit('reviewAction', a.id, 'CLOSED')">Close</button>
          </div>
        </li>
      </ul>
    </div>
  </section>
</template>
