import { useState, useEffect } from 'react'
import { useDebounce } from '../hooks/useDebounce'

export function DestinationSearch({ selectedDestinations, onSelectionChange }) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState({ cities: [], countries: [] })
  const [expandedCountry, setExpandedCountry] = useState(null)  // iso2 of expanded country
  const [countryExpansions, setCountryExpansions] = useState({}) // iso2 -> [cities]
  const [showDropdown, setShowDropdown] = useState(false)

  const API_URL = import.meta.env.VITE_API_URL
  const debouncedQuery = useDebounce(query, 300)

  // Fires only when debouncedQuery changes — not on every keystroke

  useEffect(() => {
    if (query.trim().length < 2) {
        setShowDropdown(false)
        setResults({ cities: [], countries: [] })
    }
    }, [query])
  useEffect(() => {
    if (debouncedQuery.trim().length < 2) {
      setResults({ cities: [], countries: [] })
      setShowDropdown(false)
      return
    }

    fetch(`${API_URL}/destinations/search?q=${debouncedQuery}`)
      .then(res => res.json())
      .then(data => {
        setResults(data)
        setShowDropdown(true)
      })
      .catch(err => console.error('Search error:', err))
  }, [debouncedQuery])

  function handleCountryClick(iso2) {
    // If already expanded, collapse it
    if (expandedCountry === iso2) {
      setExpandedCountry(null)
      return
    }

    // If we already fetched this country's cities, just expand
    if (countryExpansions[iso2]) {
      setExpandedCountry(iso2)
      return
    }

    // Otherwise fetch and store
    fetch(`${API_URL}/destinations/country/${iso2}`)
      .then(res => res.json())
      .then(data => {
        setCountryExpansions(prev => ({ ...prev, [iso2]: data.cities }))
        setExpandedCountry(iso2)
      })
      .catch(err => console.error('Country expand error:', err))
  }

  function handleCitySelect(city) {
    const alreadySelected = selectedDestinations.some(d => d.id === city.id)
    if (alreadySelected) {
      onSelectionChange(selectedDestinations.filter(d => d.id !== city.id))
    } else {
      onSelectionChange([...selectedDestinations, city])
    }
  }

  function removeDestination(id) {
    onSelectionChange(selectedDestinations.filter(d => d.id !== id))
  }

  return (
    <div>
      <input
        type="text"
        value={query}
        onChange={e => setQuery(e.target.value)}
        placeholder="Search destinations..."
      />

      {showDropdown && (
        <ul style={{ border: '1px solid #ccc', listStyle: 'none', padding: 0 }}>

          {results.cities.map(city => (
            <li
              key={city.id}
              onClick={() => handleCitySelect(city)}
              style={{ cursor: 'pointer', padding: '4px 8px' }}
            >
              {city.name}, {city.iso2}
              {selectedDestinations.some(d => d.id === city.id) && ' ✓'}
            </li>
          ))}

          {results.countries.map(country => (
            <li key={country.iso2}>
              <div
                onClick={() => handleCountryClick(country.iso2)}
                style={{ cursor: 'pointer', padding: '4px 8px', fontWeight: 'bold' }}
              >
                {country.name} ({country.city_count} cities) {expandedCountry === country.iso2 ? '▲' : '▼'}
              </div>

              {expandedCountry === country.iso2 && countryExpansions[country.iso2] && (
                <ul style={{ listStyle: 'none', paddingLeft: '16px' }}>
                  {countryExpansions[country.iso2].map(city => (
                    <li
                      key={city.id}
                      onClick={() => handleCitySelect(city)}
                      style={{ cursor: 'pointer', padding: '4px 8px' }}
                    >
                      {city.name}
                      {selectedDestinations.some(d => d.id === city.id) && ' ✓'}
                    </li>
                  ))}
                </ul>
              )}
            </li>
          ))}
        </ul>
      )}

      {/* Selected destinations as chips */}
      <div style={{ marginTop: '8px', display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
        {selectedDestinations.map((dest, index) => (
          <span key={dest.id} style={{ background: '#e0e0e0', padding: '4px 8px', borderRadius: '4px' }}>
            {index + 1}. {dest.name}
            <button onClick={() => removeDestination(dest.id)}>×</button>
          </span>
        ))}
      </div>
    </div>
  )
}