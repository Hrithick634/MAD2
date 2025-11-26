<template>
  <div class="mb-3">
    <button class="btn btn-success" @click="triggerExport">
      Export Reservations to CSV
    </button>
  </div>
</template>

<script>
export default {
  name: 'ExportCSV',
  methods: {
    triggerExport() {
      this.$emit('export')
    }
  }
}
</script>
