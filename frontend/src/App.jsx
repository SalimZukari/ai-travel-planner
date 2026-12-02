import { useState, useEffect } from 'react'
import { DestinationSearch } from './components/DestinationSearch'
import { TripForm } from './components/TripForm'
import { TripHistory } from './components/TripHistory'

function App() {
  const [selectedDestinations, setSelectedDestinations] = useState([])
  const [trips, setTrips] = useState([])
  const API_URL = import.meta.env.VITE_API_URL

  // Load trip history on mount
  useEffect(() => {
    fetch(`${API_URL}/trips`)
      .then(res => res.json())
      .then(data => setTrips(data))
      .catch(err => console.error('Failed to load trips:', err))
  }, [])

  function handleTripCreated(newTrip) {
    setTrips(prev => [newTrip, ...prev])  // prepend so newest is first
    setSelectedDestinations([])           // clear selections after submit
  }

  // Replace a trip in the list, e.g. when its itinerary has been generated
  function handleTripUpdated(updatedTrip) {
    setTrips(prev => prev.map(t => (t.id === updatedTrip.id ? updatedTrip : t)))
  }

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto', padding: '24px' }}>
      <h1>AI Travel Planner</h1>
      <DestinationSearch
        selectedDestinations={selectedDestinations}
        onSelectionChange={setSelectedDestinations}
      />
      <TripForm
        selectedDestinations={selectedDestinations}
        onTripCreated={handleTripCreated}
        onTripUpdated={handleTripUpdated}
      />
      <TripHistory trips={trips} onTripUpdated={handleTripUpdated} />
    </div>
  )
}

export default App