<script setup lang="ts">
import { onMounted, ref } from 'vue';

interface Supplier {
  id: number;
  code: string;
  name: string;
  category: string;
  country: string;
  compliance_verified: boolean;
  reliability_score: number;
  risk_tier: string;
}

const config = useRuntimeConfig();
const api = config.public.apiUrl as string;

const token = ref<string | null>(null);
const email = ref('analyst@vendortrust.local');
const password = ref('Vendor123!');
const errorMsg = ref<string | null>(null);

const suppliers = ref<Supplier[]>([]);
const selected = ref<any>(null);
const poRef = ref('PO-999');
const daysLate = ref(0);
const unitsReceived = ref(100);
const unitsDefective = ref(0);
const actionTitle = ref('');

async function req<T>(path: string, opts: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' };
  if (token.value) headers.Authorization = `Bearer ${token.value}`;
  const res = await fetch(`${api}${path}`, { ...opts, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Request failed');
  }
  return res.json();
}

async function login() {
  errorMsg.value = null;
  try {
    const res = await req<{ access_token: string }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email: email.value, password: password.value }),
    });
    token.value = res.access_token;
    localStorage.setItem('vendortrust_token', res.access_token);
    await loadSuppliers();
  } catch (e: any) {
    errorMsg.value = e.message;
  }
}

async function loadSuppliers() {
  suppliers.value = await req<Supplier[]>('/suppliers');
  if (suppliers.value.length && !selected.value) {
    await selectSupplier(suppliers.value[0].id);
  }
}

async function selectSupplier(id: number) {
  selected.value = await req(`/suppliers/${id}/scorecard`);
}

async function addDelivery() {
  if (!selected.value) return;
  await req(`/suppliers/${selected.value.supplier.id}/deliveries`, {
    method: 'POST',
    body: JSON.stringify({
      po_reference: poRef.value,
      days_late: Number(daysLate.value),
      units_received: Number(unitsReceived.value),
      units_defective: Number(unitsDefective.value),
    }),
  });
  await loadSuppliers();
  await selectSupplier(selected.value.supplier.id);
}

async function addAction() {
  if (!selected.value || !actionTitle.value.trim()) return;
  await req(`/suppliers/${selected.value.supplier.id}/actions`, {
    method: 'POST',
    body: JSON.stringify({ title: actionTitle.value, severity: 'HIGH', owner_name: 'Nadia Chen' }),
  });
  actionTitle.value = '';
  await selectSupplier(selected.value.supplier.id);
}

async function reviewAction(id: number, status: string) {
  await req(`/actions/${id}/review`, { method: 'PATCH', body: JSON.stringify({ status }) });
  await selectSupplier(selected.value.supplier.id);
}

onMounted(async () => {
  const saved = localStorage.getItem('vendortrust_token');
  if (saved) {
    token.value = saved;
    try { await loadSuppliers(); } catch { token.value = null; }
  }
});
</script>

<template>
  <div class="min-h-screen bg-slate-50 text-slate-900">
    <main v-if="!token" class="min-h-screen flex items-center justify-center p-6">
      <form class="w-full max-w-md rounded-2xl bg-white border border-slate-200 p-8 space-y-4 shadow-sm" @submit.prevent="login">
        <p class="text-xs font-mono uppercase tracking-widest text-indigo-700">VendorTrust</p>
        <h1 class="text-2xl font-semibold">Supplier Reliability Intelligence</h1>
        <input v-model="email" type="email" required class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
        <input v-model="password" type="password" required class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
        <p v-if="errorMsg" class="text-sm text-red-700">{{ errorMsg }}</p>
        <button type="submit" class="w-full rounded-lg bg-indigo-700 py-2.5 text-sm font-medium text-white hover:bg-indigo-800">Sign In</button>
      </form>
    </main>

    <div v-else class="max-w-7xl mx-auto p-6 space-y-6">
      <header class="flex items-center justify-between border-b border-slate-200 pb-4">
        <div>
          <h1 class="text-xl font-semibold">VendorTrust Scorecards</h1>
          <p class="text-sm text-slate-600">ML-assisted supplier risk, delivery timeliness, defect rates & CAPA reviews.</p>
        </div>
        <button class="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs" @click="token = null">Sign Out</button>
      </header>

      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <aside class="rounded-xl bg-white border border-slate-200 p-4 space-y-2">
          <h2 class="text-sm font-semibold text-slate-700">Suppliers</h2>
          <button
            v-for="s in suppliers"
            :key="s.id"
            class="w-full text-left rounded-lg border p-3 hover:bg-slate-50"
            :class="selected?.supplier?.id === s.id ? 'border-indigo-600 bg-indigo-50/40' : 'border-slate-200'"
            @click="selectSupplier(s.id)"
          >
            <div class="flex justify-between items-center">
              <span class="font-medium text-sm">{{ s.name }}</span>
              <span class="font-mono text-xs px-2 py-0.5 rounded bg-slate-100">{{ s.reliability_score }}</span>
            </div>
            <p class="text-xs text-slate-500 mt-1">{{ s.code }} · {{ s.category }} · Risk: {{ s.risk_tier }}</p>
          </button>
        </aside>

        <section v-if="selected" class="lg:col-span-2 space-y-6">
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

          <form class="rounded-xl bg-white border border-slate-200 p-4 grid grid-cols-2 sm:grid-cols-5 gap-2" @submit.prevent="addDelivery">
            <input v-model="poRef" placeholder="PO Ref" class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
            <input v-model.number="daysLate" type="number" min="0" placeholder="Days Late" class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
            <input v-model.number="unitsReceived" type="number" min="1" placeholder="Units" class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
            <input v-model.number="unitsDefective" type="number" min="0" placeholder="Defects" class="rounded border border-slate-300 px-2 py-1.5 text-sm" />
            <button type="submit" class="rounded bg-indigo-700 text-white text-sm font-medium px-3 py-1.5">Log Delivery</button>
          </form>

          <div class="rounded-xl bg-white border border-slate-200 p-4 space-y-3">
            <h3 class="font-semibold text-sm">Corrective Actions</h3>
            <form class="flex gap-2" @submit.prevent="addAction">
              <input v-model="actionTitle" placeholder="New corrective action..." class="flex-1 rounded border border-slate-300 px-3 py-1.5 text-sm" />
              <button type="submit" class="rounded bg-slate-900 text-white px-3 py-1.5 text-sm">Open CAPA</button>
            </form>
            <ul class="divide-y divide-slate-100 text-sm">
              <li v-for="a in selected.actions" :key="a.id" class="py-2 flex items-center justify-between gap-2">
                <span>{{ a.title }} <span class="font-mono text-xs text-slate-500">({{ a.status }})</span></span>
                <button v-if="a.status === 'OPEN'" class="rounded bg-emerald-700 text-white px-2 py-1 text-xs" @click="reviewAction(a.id, 'VERIFIED')">Verify</button>
              </li>
            </ul>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
