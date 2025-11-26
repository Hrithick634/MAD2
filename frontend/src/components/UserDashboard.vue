<template>
  <div class="container mt-4">
    <h2>User Dashboard</h2>
    
    <div class="row mt-4">
      <div class="col-md-12">
        <div v-if="activeReservation" class="alert alert-info">
          <h5>Active Reservation</h5>
          <p><strong>Location:</strong> {{ activeReservation.lot_name }}</p>
          <p><strong>Address:</strong> {{ activeReservation.lot_address }}</p>
          <p><strong>Spot ID:</strong> {{ activeReservation.spot_id }}</p>
          <p><strong>Parking Since:</strong> {{ formatDate(activeReservation.parking_timestamp) }}</p>
          <button class="btn btn-danger" @click="releaseSpot">Release Spot</button>
        </div>
        <div v-else class="alert alert-success">
          <p>No active reservation. Book a parking spot below!</p>
        </div>
      </div>
    </div>

    <div class="row mt-4">
      <div class="col-md-12">
        <h4>Available Parking Lots</h4>
        <ParkingLotList @book="bookSpot" :disabled="!!activeReservation" />
      </div>
    </div>

    <div class="row mt-4">
      <div class="col-md-12">
        <h4>My Parking History</h4>
        <ExportCSV @export="exportReservations" />
        <ParkingSummary :reservations="reservations" />
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import ParkingLotList from './ParkingLotList.vue'
import ParkingSummary from './ParkingSummary.vue'
import ExportCSV from './ExportCSV.vue'

const API_URL = '/api'

export default {
  name: 'UserDashboard',
  components: {
    ParkingLotList,
    ParkingSummary,
    ExportCSV
  },
  data() {
    return {
      activeReservation: null,
      reservations: []
    }
  },
  mounted() {
    this.loadData()
  },
  methods: {
    getAuthHeaders() {
      const token = localStorage.getItem('token')
      return { Authorization: `Bearer ${token}` }
    },
    async loadData() {
      try {
        const [activeRes, reservationsRes] = await Promise.all([
          axios.get(`${API_URL}/user/active-reservation`, { headers: this.getAuthHeaders() }).catch(() => ({ data: null })),
          axios.get(`${API_URL}/user/reservations`, { headers: this.getAuthHeaders() })
        ])
        
        this.activeReservation = activeRes.data
        this.reservations = reservationsRes.data
      } catch (error) {
        console.error('Error loading data:', error)
        if (error.response?.status === 401) {
          this.$router.push('/login')
        }
      }
    },
    async bookSpot(lotId) {
      try {
        const response = await axios.post(`${API_URL}/user/book-spot`, 
          { lot_id: lotId },
          { headers: this.getAuthHeaders() }
        )
        alert(response.data.message)
        this.loadData()
      } catch (error) {
        alert(error.response?.data?.error || 'Booking failed')
      }
    },
    async releaseSpot() {
      if (!confirm('Are you sure you want to release this spot?')) return
      
      try {
        const response = await axios.put(
          `${API_URL}/user/release-spot/${this.activeReservation.id}`,
          {},
          { headers: this.getAuthHeaders() }
        )
        alert(`${response.data.message}\nCost: $${response.data.cost}`)
        this.loadData()
      } catch (error) {
        alert(error.response?.data?.error || 'Release failed')
      }
    },
    async exportReservations() {
      try {
        const response = await axios.post(`${API_URL}/job/export-csv`, {}, {
          headers: this.getAuthHeaders()
        })
        alert(`Export started! Task ID: ${response.data.task_id}`)
      } catch (error) {
        alert(error.response?.data?.error || 'Export failed')
      }
    },
    formatDate(dateString) {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleString()
    }
  }
}
</script>
