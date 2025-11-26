<template>
  <div>
    <table class="table table-striped">
      <thead>
        <tr>
          <th>Reservation ID</th>
          <th>Location</th>
          <th>Parking Time</th>
          <th>Leaving Time</th>
          <th>Cost</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="reservation in reservations" :key="reservation.id">
          <td>{{ reservation.id }}</td>
          <td>{{ reservation.lot_name }}</td>
          <td>{{ formatDate(reservation.parking_timestamp) }}</td>
          <td>{{ formatDate(reservation.leaving_timestamp) }}</td>
          <td>{{ reservation.parking_cost ? `$${reservation.parking_cost.toFixed(2)}` : 'N/A' }}</td>
          <td>
            <span :class="reservation.leaving_timestamp ? 'badge bg-success' : 'badge bg-primary'">
              {{ reservation.leaving_timestamp ? 'Completed' : 'Active' }}
            </span>
          </td>
        </tr>
        <tr v-if="reservations.length === 0">
          <td colspan="6" class="text-center">No reservations found</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
export default {
  name: 'ParkingSummary',
  props: {
    reservations: {
      type: Array,
      required: true
    }
  },
  methods: {
    formatDate(dateString) {
      if (!dateString) return 'Active'
      return new Date(dateString).toLocaleString()
    }
  }
}
</script>
