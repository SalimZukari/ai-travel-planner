import { useState } from 'react'
import { requestItinerary } from '../api'

export function TripForm({ selectedDestinations, onTripCreated, onTripUpdated }) {
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState('')  // '', 'saving' or 'planning'
  const [error, setError] = useState(null)
  const API_URL = import.meta.env.VITE_API_URL

  function handleSubmit() {
    if (!description.trim()) {
      setError('Please enter a trip description.')
      return
    }
    if (selectedDestinations.length === 0) {
      setError('Please select at least one destination.')
      return
    }

    setLoading('saving')
    setError(null)

    fetch(`${API_URL}/trips`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        description,
        destination_ids: selectedDestinations.map(d => d.id)
      })
    })
      .then(res => {
        if (!res.ok) throw new Error('Failed to create trip')
        return res.json()
      })
      .then(data => {
        setDescription('')
        onTripCreated(data)  // tell App a new trip was created
        setLoading('planning')
        // The trip is saved; now ask the AI for the day-by-day itinerary
        return requestItinerary(data.id).then(onTripUpdated)
      })
      .catch(err => setError(err.message))
      .finally(() => setLoading(''))
  }

  return (
    <div>
      <h2>Describe your trip</h2>
      <textarea
        value={description}
        onChange={e => setDescription(e.target.value)}
        placeholder="e.g. Two weeks in summer, interested in food and history, mid-range budget..."
        rows={4}
        cols={50}
      />
      <br />
      <button onClick={handleSubmit} disabled={loading !== '' || selectedDestinations.length === 0}>
        {loading === 'saving' ? 'Saving trip...' : loading === 'planning' ? 'Planning your itinerary...' : 'Plan my trip'}
      </button>
      {error && <p style={{ color: 'red' }}>{error}</p>}
    </div>
  )
}