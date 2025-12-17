import React, { useState, useEffect, useRef } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMapEvents } from 'react-leaflet';
import { searchAPI } from '../services/api';
import ListingCard from './ListingCard';
import FiltersPanel from './FiltersPanel';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

// Fix for default marker icon in react-leaflet
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

// Isla Vista center coordinates
const IV_CENTER = [34.4131, -119.8610];
const DEFAULT_ZOOM = 15;

function MapBoundsUpdater({ onBoundsChange }) {
  const map = useMapEvents({
    moveend: () => {
      const bounds = map.getBounds();
      onBoundsChange({
        north: bounds.getNorth(),
        south: bounds.getSouth(),
        east: bounds.getEast(),
        west: bounds.getWest(),
      });
    },
  });
  return null;
}

function MapView() {
  const [listings, setListings] = useState([]);
  const [selectedListing, setSelectedListing] = useState(null);
  const [filters, setFilters] = useState({
    minRent: null,
    maxRent: null,
    minNetCost: null,
    maxNetCost: null,
    bedrooms: null,
    bathrooms: null,
    parkingRequired: null,
    laundryType: null,
  });
  const [bounds, setBounds] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // Initial load with default bounds
    const defaultBounds = {
      north: IV_CENTER[0] + 0.01,
      south: IV_CENTER[0] - 0.01,
      east: IV_CENTER[1] + 0.01,
      west: IV_CENTER[1] - 0.01,
    };
    loadListings(defaultBounds);
  }, []);

  useEffect(() => {
    if (bounds) {
      loadListings(bounds);
    }
  }, [bounds, filters]);

  const loadListings = async (mapBounds) => {
    setLoading(true);
    try {
      // First get listings in map bounds
      const mapResponse = await searchAPI.getMapListings(mapBounds);
      let mapListings = mapResponse.data;

      // Then apply filters
      if (Object.values(filters).some(v => v !== null && v !== '')) {
        const searchParams = {};
        if (filters.minRent) searchParams.min_rent = filters.minRent;
        if (filters.maxRent) searchParams.max_rent = filters.maxRent;
        if (filters.minNetCost) searchParams.min_net_cost = filters.minNetCost;
        if (filters.maxNetCost) searchParams.max_net_cost = filters.maxNetCost;
        if (filters.bedrooms) searchParams.bedrooms = filters.bedrooms;
        if (filters.bathrooms) searchParams.bathrooms = filters.bathrooms;
        if (filters.parkingRequired !== null) searchParams.parking_required = filters.parkingRequired;
        if (filters.laundryType) searchParams.laundry_type = filters.laundryType;

        const searchResponse = await searchAPI.search(searchParams);
        const filteredListings = searchResponse.data;

        // Intersect map bounds with filtered results
        const filteredIds = new Set(filteredListings.map(l => l.id));
        mapListings = mapListings.filter(l => filteredIds.has(l.id));
      }

      setListings(mapListings);
    } catch (error) {
      console.error('Error loading listings:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleBoundsChange = (newBounds) => {
    setBounds(newBounds);
  };

  return (
    <div className="main-content">
      <FiltersPanel filters={filters} onFiltersChange={setFilters} />
      <div className="map-container">
        <MapContainer
          center={IV_CENTER}
          zoom={DEFAULT_ZOOM}
          style={{ height: '100%', width: '100%' }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <MapBoundsUpdater onBoundsChange={handleBoundsChange} />
          {listings.map((listing) => {
            if (!listing.lat || !listing.lng) return null;
            return (
              <Marker
                key={listing.id}
                position={[listing.lat, listing.lng]}
                eventHandlers={{
                  click: () => setSelectedListing(listing),
                }}
              >
                <Popup>
                  <div>
                    <h3>{listing.address || 'Address not available'}</h3>
                    <p className="price">${listing.base_rent?.toLocaleString()}/mo</p>
                    {listing.net_monthly_cost && (
                      <p className="net-cost">
                        Net: ${listing.net_monthly_cost.toLocaleString()}/mo
                      </p>
                    )}
                    {listing.bedrooms && <p>{listing.bedrooms} bed / {listing.bathrooms || '?'} bath</p>}
                  </div>
                </Popup>
              </Marker>
            );
          })}
        </MapContainer>
        {selectedListing && (
          <div style={{
            position: 'absolute',
            bottom: 20,
            left: '50%',
            transform: 'translateX(-50%)',
            maxWidth: '600px',
            width: '90%',
            zIndex: 1000,
          }}>
            <ListingCard
              listing={selectedListing}
              onClose={() => setSelectedListing(null)}
            />
          </div>
        )}
        {loading && (
          <div style={{
            position: 'absolute',
            top: 20,
            right: 20,
            background: 'white',
            padding: '1rem',
            borderRadius: '8px',
            boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
            zIndex: 1000,
          }}>
            Loading listings...
          </div>
        )}
      </div>
    </div>
  );
}

export default MapView;

