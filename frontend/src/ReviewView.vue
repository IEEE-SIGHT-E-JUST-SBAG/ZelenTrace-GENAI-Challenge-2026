<script setup>
import { computed, onMounted, ref } from 'vue';

const record = ref(null);
const selected = ref(null);
const error = ref('');
const exported = ref(null);

async function api(path, body) {
  error.value = '';
  const response = await fetch(`/api/packages${path}`, body && {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) {
    error.value = data.error;
    throw new Error(data.error);
  }
  return data;
}

const url = () => `/${record.value.package_id}`;
const reload = async (id) => { record.value = await api(`/${id}`); };

onMounted(async () => {
  const [first] = await api('');
  if (!first) { error.value = 'No staged packages. Run `make demo-data` first.'; return; }
  await reload(first.package_id);
  selected.value = record.value.rows[0];
});

const locked = computed(() => record.value?.status !== 'pending_review');
const evidence = computed(() =>
  record.value?.items.find((i) => i.id === selected.value?.item_id)?.evidence);
// Text is split and interpolated, never injected as HTML: documents are untrusted.
const parts = computed(() => {
  const doc = record.value?.documents.find((d) => d.id === evidence.value?.doc_id);
  if (!doc) return null;
  const { start, end } = evidence.value;
  return [doc.text.slice(0, start), doc.text.slice(start, end), doc.text.slice(end)];
});

async function decide(row, decision) {
  const body = { decision };
  if (decision === 'correct') {
    const field = row.kind === 'tree' ? 'tree_id' : 'quantity';
    const value = window.prompt(`Correct ${field}`, row[field] ?? '');
    const note = value && window.prompt('Reason for the correction');
    if (!note) return;
    body.correction = { [field]: field === 'quantity' ? Number(value) : value };
    body.note = note;
  }
  await api(`${url()}/rows/${encodeURIComponent(row.row_id)}`, body);
  await reload(record.value.package_id);
  selected.value = record.value.rows.find((r) => r.row_id === row.row_id);
}

async function approve() {
  await api(`${url()}/approve`, {});
  await reload(record.value.package_id);
  exported.value = await api(`${url()}/export`);
}
</script>

<template>
  <main>
    <header>
      <h1>ZelenTrace</h1>
      <span v-if="record">{{ record.package_id }} · {{ record.status.replaceAll('_', ' ') }}</span>
    </header>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <div v-if="record" class="columns">
      <section>
        <h2>Extracted facts</h2>
        <p v-for="w in record.warnings" :key="w" class="warn">{{ w }}</p>
        <article v-for="row in record.rows" :key="row.row_id" tabindex="0"
          :class="{ active: selected?.row_id === row.row_id }"
          @click="selected = row" @keyup.enter="selected = row">
          <strong v-if="row.kind === 'tree'">
            {{ row.tree_id ?? 'No Cadastre record' }} · {{ row.status }} · score {{ row.confidence }}
          </strong>
          <strong v-else>
            Plant {{ row.quantity }} saplings within {{ row.deadline_months ?? '?' }} months
          </strong>
          <p v-for="w in row.warnings" :key="w" class="warn">{{ w }}</p>
          <div>
            <button v-for="d in ['confirm', 'correct', 'reject']" :key="d" :disabled="locked"
              :aria-pressed="row.decision === d" @click.stop="decide(row, d)">{{ d }}</button>
          </div>
        </article>
        <button class="approve" :disabled="locked || record.rows.some((r) => !r.decision)"
          @click="approve">Approve staged update</button>
        <pre v-if="exported">{{ exported }}</pre>
      </section>
      <section>
        <h2>Source document <small v-if="evidence">page {{ evidence.page }}</small></h2>
        <pre v-if="parts">{{ parts[0] }}<mark>{{ parts[1] }}</mark>{{ parts[2] }}</pre>
        <p v-else class="warn">No verified source span. Check the original file.</p>
      </section>
    </div>
  </main>
</template>

<style>
body { margin: 0; font-family: system-ui, sans-serif; background: #f5f7f5; color: #17241b; }
main { max-width: 1200px; margin: auto; padding: 1rem; }
header { display: flex; gap: 1rem; align-items: baseline; }
.columns { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 1rem; }
article { background: #fff; border: 2px solid #dde5dd; border-radius: 8px; padding: .7rem; margin-bottom: .6rem; cursor: pointer; }
article.active { border-color: #2f7d46; }
button { margin-right: .4rem; padding: .3rem .8rem; text-transform: capitalize; }
button[aria-pressed='true'], .approve { background: #2f7d46; color: #fff; }
button:disabled { opacity: .5; }
pre { background: #fff; padding: 1rem; white-space: pre-wrap; border-radius: 8px; }
.warn { color: #9a5700; margin: .3rem 0; }
.error { color: #b00020; }
</style>
