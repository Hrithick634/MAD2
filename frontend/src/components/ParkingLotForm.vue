<template>
  <div v-if="show" class="modal d-block" tabindex="-1" style="background-color: rgba(0,0,0,0.5);">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">{{ lot ? 'Edit' : 'Create' }} Parking Lot</h5>
          <button type="button" class="btn-close" @click="close"></button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="submit">
            <div class="mb-3">
              <label class="form-label">Location Name</label>
              <input type="text" class="form-control" v-model="formData.prime_location_name" required>
            </div>
            <div class="mb-3">
              <label class="form-label">Price per Hour ($)</label>
              <input type="number" step="0.01" class="form-control" v-model.number="formData.price" required>
            </div>
            <div class="mb-3">
              <label class="form-label">Address</label>
              <input type="text" class="form-control" v-model="formData.address" required>
            </div>
            <div class="mb-3">
              <label class="form-label">PIN Code</label>
              <input type="text" class="form-control" v-model="formData.pin_code" required>
            </div>
            <div class="mb-3">
              <label class="form-label">Number of Spots</label>
              <input type="number" class="form-control" v-model.number="formData.number_of_spots" required>
            </div>
            <button type="submit" class="btn btn-primary">{{ lot ? 'Update' : 'Create' }}</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

const API_URL = '/api'

export default {
  name: 'ParkingLotForm',
  props: {
    show: Boolean,
    lot: Object
  },
  data() {
    return {
      formData: {
        prime_location_name: '',
        price: '',
        address: '',
        pin_code: '',
        number_of_spots: ''
      }
    }
  },
  watch: {
    lot: {
      immediate: true,
      handler(newLot) {
        if (newLot) {
          this.formData = { ...newLot }
        } else {
          this.resetForm()
        }
      }
    }
  },
  methods: {
    getAuthHeaders() {
      const token = localStorage.getItem('token')
      return { Authorization: `Bearer ${token}` }
    },
    async submit() {
      try {
        if (this.lot) {
          await axios.put(`${API_URL}/admin/parking-lots/${this.lot.id}`, this.formData, {
            headers: this.getAuthHeaders()
          })
          alert('Parking lot updated successfully')
        } else {
          await axios.post(`${API_URL}/admin/parking-lots`, this.formData, {
            headers: this.getAuthHeaders()
          })
          alert('Parking lot created successfully')
        }
        this.$emit('refresh')
        this.close()
      } catch (error) {
        alert(error.response?.data?.error || 'Operation failed')
      }
    },
    close() {
      this.resetForm()
      this.$emit('close')
    },
    resetForm() {
      this.formData = {
        prime_location_name: '',
        price: '',
        address: '',
        pin_code: '',
        number_of_spots: ''
      }
    }
  }
}
</script>
