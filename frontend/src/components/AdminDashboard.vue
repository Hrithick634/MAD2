<template>
  <div class="container mt-4">
    <h2>Admin Dashboard</h2>
    
    <div class="row mt-4">
      <div class="col-md-3">
        <div class="card text-white bg-primary mb-3">
          <div class="card-body">
            <h5 class="card-title">Total Lots</h5>
            <p class="card-text fs-3">{{ stats.total_lots }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-white bg-success mb-3">
          <div class="card-body">
            <h5 class="card-title">Available Spots</h5>
            <p class="card-text fs-3">{{ stats.available_spots }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-white bg-warning mb-3">
          <div class="card-body">
            <h5 class="card-title">Occupied Spots</h5>
            <p class="card-text fs-3">{{ stats.occupied_spots }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-white bg-info mb-3">
          <div class="card-body">
            <h5 class="card-title">Total Users</h5>
            <p class="card-text fs-3">{{ stats.total_users }}</p>
          </div>
        </div>
      </div>
    </div>

    <div class="row mt-4">
      <div class="col-md-12">
        <button class="btn btn-primary mb-3" @click="showCreateModal = true">Create New Parking Lot</button>
        <ParkingLotForm 
          :show="showCreateModal" 
          @close="showCreateModal = false" 
          @refresh="loadData"
        />
      </div>
    </div>

    <div class="row">
      <div class="col-md-12">
        <h4>Parking Lots</h4>
        <table class="table table-striped">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Address</th>
              <th>Price/Hour</th>
              <th>Total Spots</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="lot in parkingLots" :key="lot.id">
              <td>{{ lot.id }}</td>
              <td>{{ lot.prime_location_name }}</td>
              <td>{{ lot.address }}, {{ lot.pin_code }}</td>
              <td>${{ lot.price }}</td>
              <td>{{ lot.number_of_spots }}</td>
              <td>
                <button class="btn btn-sm btn-warning me-2" @click="editLot(lot)">Edit</button>
                <button class="btn btn-sm btn-danger" @click="deleteLot(lot.id)">Delete</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <ParkingLotForm 
      :show="showEditModal" 
      :lot="selectedLot"
      @close="showEditModal = false" 
      @refresh="loadData"
    />
  </div>
</template>

<script>
import axios from 'axios'
import ParkingLotForm from './ParkingLotForm.vue'

const API_URL = '/api'

export default {
  name: 'AdminDashboard',
  components: {
    ParkingLotForm
  },
  data() {
    return {
      stats: {
        total_lots: 0,
        total_spots: 0,
        available_spots: 0,
        occupied_spots: 0,
        total_users: 0
      },
      parkingLots: [],
      showCreateModal: false,
      showEditModal: false,
      selectedLot: null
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
        const [statsRes, lotsRes] = await Promise.all([
          axios.get(`${API_URL}/admin/stats`, { headers: this.getAuthHeaders() }),
          axios.get(`${API_URL}/admin/parking-lots`, { headers: this.getAuthHeaders() })
        ])
        
        this.stats = statsRes.data
        this.parkingLots = lotsRes.data
      } catch (error) {
        console.error('Error loading data:', error)
        if (error.response?.status === 401) {
          this.$router.push('/login')
        }
      }
    },
    editLot(lot) {
      this.selectedLot = { ...lot }
      this.showEditModal = true
    },
    async deleteLot(lotId) {
      if (!confirm('Are you sure you want to delete this parking lot?')) return
      
      try {
        await axios.delete(`${API_URL}/admin/parking-lots/${lotId}`, {
          headers: this.getAuthHeaders()
        })
        alert('Parking lot deleted successfully')
        this.loadData()
      } catch (error) {
        alert(error.response?.data?.error || 'Failed to delete parking lot')
      }
    }
  }
}
</script>
