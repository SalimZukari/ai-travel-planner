const API_URL = import.meta.env.VITE_API_URL

// Ask the backend to generate (or regenerate) the itinerary for a saved trip.
// Resolves with the updated trip, or rejects with the server's error message.
export function requestItinerary(tripId) {
  return fetch(`${API_URL}/trips/${tripId}/itinerary`, { method: 'POST' })
    .then(async res => {
      const data = await res.json().catch(() => ({}))
      if (!res.ok) throw new Error(data.detail || 'Could not generate the itinerary')
      return data
    })
}
