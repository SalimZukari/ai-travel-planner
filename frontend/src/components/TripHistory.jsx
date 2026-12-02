import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { requestItinerary } from '../api'

function TripCard({ trip, onTripUpdated }) {
  const [open, setOpen] = useState(true)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  function generate() {
    setLoading(true)
    setError(null)
    requestItinerary(trip.id)
      .then(onTripUpdated)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }

  const route = [...trip.destinations]
    .sort((a, b) => a.order_index - b.order_index)
    .map(d => d.destination.name)
    .join(' → ')

  return (
    <div style={{ border: '1px solid #ccc', borderRadius: '8px', margin: '12px 0', padding: '12px 16px' }}>
      <p><strong>{route}</strong> · {new Date(trip.created_at).toLocaleDateString()}</p>
      <p style={{ fontStyle: 'italic' }}>{trip.description}</p>

      {trip.itinerary ? (
        <>
          <button onClick={() => setOpen(o => !o)}>{open ? 'Hide itinerary' : 'Show itinerary'}</button>{' '}
          <button onClick={generate} disabled={loading}>{loading ? 'Planning...' : 'Regenerate'}</button>
          {open && <div style={{ textAlign: 'left' }}><ReactMarkdown>{trip.itinerary.content}</ReactMarkdown></div>}
        </>
      ) : (
        <button onClick={generate} disabled={loading}>{loading ? 'Planning your itinerary...' : 'Generate itinerary'}</button>
      )}
      {error && <p style={{ color: 'red' }}>{error}</p>}
    </div>
  )
}

export function TripHistory({ trips, onTripUpdated }) {
  if (trips.length === 0) return <p>No trips yet.</p>

  return (
    <div>
      <h2>Your trips</h2>
      {trips.map(trip => (
        <TripCard key={trip.id} trip={trip} onTripUpdated={onTripUpdated} />
      ))}
    </div>
  )
}
