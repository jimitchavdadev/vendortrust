<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { vendorReq, type Supplier } from './composables/useVendorApi';

const config = useRuntimeConfig();
const api = config.public.apiUrl as string;

const token = ref<string | null>(null);
const email = ref('analyst@vendortrust.local');
const password = ref('Vendor123!');
const errorMsg = ref<string | null>(null);
const suppliers = ref<Supplier[]>([]);
const selected = ref<any>(null);
const supCode = ref('');
const supName = ref('');
const supCategory = ref('Components');

const req = <T>(path: string, opts: RequestInit = {}) => vendorReq<T>(api, token.value, path, opts);

function logout() {
  token.value = null;
  selected.value = null;
  suppliers.value = [];
  errorMsg.value = null;
  localStorage.removeItem('vendortrust_token');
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
  if (suppliers.value.length && !selected.value) await selectSupplier(suppliers.value[0].id);
}

async function selectSupplier(id: number) {
  selected.value = await req(`/suppliers/${id}/scorecard`);
}

async function createSupplier() {
  if (!supCode.value.trim() || !supName.value.trim()) return;
  errorMsg.value = null;
  try {
    const created = await req<Supplier>('/suppliers', {
      method: 'POST',
      body: JSON.stringify({ code: supCode.value, name: supName.value, category: supCategory.value }),
    });
    supCode.value = '';
    supName.value = '';
    await loadSuppliers();
    await selectSupplier(created.id);
  } catch (e: any) {
    errorMsg.value = e.message;
  }
}

async function mutate(path: string, method: string, body: unknown, reloadList = false) {
  if (!selected.value) return;
  errorMsg.value = null;
  try {
    await req(path, { method, body: JSON.stringify(body) });
    if (reloadList) await loadSuppliers();
    await selectSupplier(selected.value.supplier.id);
  } catch (e: any) {
    errorMsg.value = e.message;
  }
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
        <button class="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs" @click="logout">Sign Out</button>
      </header>

      <div v-if="errorMsg" role="alert" class="rounded-lg border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">{{ errorMsg }}</div>

      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <aside class="rounded-xl bg-white border border-slate-200 p-4 space-y-3">
          <h2 class="text-sm font-semibold text-slate-700">Suppliers</h2>
          <form class="space-y-2 border-b border-slate-100 pb-3" @submit.prevent="createSupplier">
            <div class="grid grid-cols-2 gap-2">
              <input v-model="supCode" placeholder="Code (e.g. SUP-NEW)" required class="rounded border border-slate-300 px-2 py-1 text-xs" />
              <input v-model="supCategory" placeholder="Category" required class="rounded border border-slate-300 px-2 py-1 text-xs" />
            </div>
            <div class="flex gap-2">
              <input v-model="supName" placeholder="New supplier name" required class="min-w-0 flex-1 rounded border border-slate-300 px-2 py-1 text-xs" />
              <button type="submit" class="rounded bg-indigo-700 text-white px-2.5 py-1 text-xs font-medium">Add</button>
            </div>
          </form>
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

        <ScorecardPanel
          v-if="selected"
          :selected="selected"
          @add-delivery="(p) => mutate(`/suppliers/${selected.supplier.id}/deliveries`, 'POST', p, true)"
          @add-price="(p) => mutate(`/suppliers/${selected.supplier.id}/prices`, 'POST', p, true)"
          @add-action="(p) => mutate(`/suppliers/${selected.supplier.id}/actions`, 'POST', { ...p, owner_name: 'Nadia Chen' })"
          @review-action="(id, status) => mutate(`/actions/${id}/review`, 'PATCH', { status })"
        />
      </div>
    </div>
  </div>
</template>
