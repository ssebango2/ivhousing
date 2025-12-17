import React, { useState, useEffect } from 'react';
import { listingsAPI, searchAPI } from '../services/api';
import ListingCard from './ListingCard';
import FiltersPanel from './FiltersPanel';
import { Link } from 'react-router-dom';

function ListingList() {
  const [listings, setListings] = useState([]);
  const [loading, setLoading] = useState(true);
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

  useEffect(() => {
    loadListings();
  }, [filters]);

  const loadListings = async () => {
    setLoading(true);
    try {
      const hasFilters = Object.values(filters).some(v => v !== null && v !== '');
      
      if (hasFilters) {
        const searchParams = {};
        if (filters.minRent) searchParams.min_rent = filters.minRent;
        if (filters.maxRent) searchParams.max_rent = filters.maxRent;
        if (filters.minNetCost) searchParams.min_net_cost = filters.minNetCost;
        if (filters.maxNetCost) searchParams.max_net_cost = filters.maxNetCost;
        if (filters.bedrooms) searchParams.bedrooms = filters.bedrooms;
        if (filters.bathrooms) searchParams.bathrooms = filters.bathrooms;
        if (filters.parkingRequired !== null) searchParams.parking_required = filters.parkingRequired;
        if (filters.laundryType) searchParams.laundry_type = filters.laundryType;

        const response = await searchAPI.search(searchParams);
        setListings(response.data);
      } else {
        const response = await listingsAPI.getAll();
        setListings(response.data);
      }
    } catch (error) {
      console.error('Error loading listings:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="main-content">
      <FiltersPanel filters={filters} onFiltersChange={setFilters} />
      <div style={{ flex: 1, padding: '2rem', overflowY: 'auto' }}>
        <h1>All Listings</h1>
        {loading ? (
          <p>Loading listings...</p>
        ) : listings.length === 0 ? (
          <p>No listings found. Try adjusting your filters.</p>
        ) : (
          <div>
            <p style={{ marginBottom: '1rem', color: '#666' }}>
              Showing {listings.length} listing{listings.length !== 1 ? 's' : ''}
            </p>
            {listings.map((listing) => (
              <ListingCard key={listing.id} listing={listing} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default ListingList;

