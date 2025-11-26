<template>
  <div>
    <table class="table table-striped">
      <thead>
        <tr>
          <th>Location</th>
          <th>Address</th>
          <th>Price/Hour</th>
          <th>Available Spots</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="lot in parkingLots" :key="lot.id">
          <td>{{ lot.prime_location_name }}</td>
          <td>{{ lot.address }}, {{ lot.pin_code }}</td>
          <td>${{ lot.price }}</td>
          <td>{{ lot.available_spots }} / {{ lot.number_of_spots }}</td>
          <td>
            <button 
              class="btn btn-sm btn-primary" 
              @click="$emit('book', lot.id)"
              :disabled="disabled || lot.available_spots === 0"
            >
              {{ lot.available_spots === 0 ? 'Full' : 'Book' }}
            </button>
          </td>
        </tr>
        <tr v-if="parkingLots.length === 0">
          <td colspan="5" class="text-center">No parking lots available</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import axios from 'axios'

const API_URL = '/api'

export default {
  name: 'ParkingLotList',
  props: {
    disabled: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      parkingLots: []
    }
  },
  mounted() {
    this.loadParkingLots()
  },
  methods: {
    getAuthHeaders() {
      const token = localStorage.getItem('token')
      return { Authorization: `Bearer ${token}` }
    },
    async loadParkingLots() {
      try {
        const response = await axios.get(`${API_URL}/user/parking-lots`, {
          headers: this.getAuthHeaders()
        })
        this.parkingLots = response.data
      } catch (error) {
        console.error('Error loading parking lots:', error)
      }
    }
  }
}
</script>
