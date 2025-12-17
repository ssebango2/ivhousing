import React from 'react';

function FiltersPanel({ filters, onFiltersChange }) {
  const updateFilter = (key, value) => {
    onFiltersChange({
      ...filters,
      [key]: value === '' ? null : value,
    });
  };

  return (
    <div className="filters-panel">
      <h2>Filters</h2>

      <div className="filter-group">
        <label>Base Rent (min)</label>
        <input
          type="number"
          value={filters.minRent || ''}
          onChange={(e) => updateFilter('minRent', e.target.value)}
          placeholder="Min rent"
        />
      </div>

      <div className="filter-group">
        <label>Base Rent (max)</label>
        <input
          type="number"
          value={filters.maxRent || ''}
          onChange={(e) => updateFilter('maxRent', e.target.value)}
          placeholder="Max rent"
        />
      </div>

      <div className="filter-group">
        <label>Net Cost (min)</label>
        <input
          type="number"
          value={filters.minNetCost || ''}
          onChange={(e) => updateFilter('minNetCost', e.target.value)}
          placeholder="Min net cost"
        />
      </div>

      <div className="filter-group">
        <label>Net Cost (max)</label>
        <input
          type="number"
          value={filters.maxNetCost || ''}
          onChange={(e) => updateFilter('maxNetCost', e.target.value)}
          placeholder="Max net cost"
        />
      </div>

      <div className="filter-group">
        <label>Bedrooms</label>
        <select
          value={filters.bedrooms || ''}
          onChange={(e) => updateFilter('bedrooms', e.target.value)}
        >
          <option value="">Any</option>
          <option value="1">1</option>
          <option value="2">2</option>
          <option value="3">3</option>
          <option value="4">4+</option>
        </select>
      </div>

      <div className="filter-group">
        <label>Bathrooms</label>
        <select
          value={filters.bathrooms || ''}
          onChange={(e) => updateFilter('bathrooms', e.target.value)}
        >
          <option value="">Any</option>
          <option value="1">1</option>
          <option value="1.5">1.5</option>
          <option value="2">2</option>
          <option value="2.5">2.5</option>
          <option value="3">3+</option>
        </select>
      </div>

      <div className="filter-group">
        <label>Parking</label>
        <select
          value={filters.parkingRequired === null ? '' : filters.parkingRequired}
          onChange={(e) => updateFilter('parkingRequired', e.target.value === '' ? null : e.target.value === 'true')}
        >
          <option value="">Any</option>
          <option value="true">Required</option>
          <option value="false">Not Required</option>
        </select>
      </div>

      <div className="filter-group">
        <label>Laundry</label>
        <select
          value={filters.laundryType || ''}
          onChange={(e) => updateFilter('laundryType', e.target.value)}
        >
          <option value="">Any</option>
          <option value="in_unit">In-Unit</option>
          <option value="shared">Shared</option>
          <option value="none">None</option>
        </select>
      </div>

      <button
        onClick={() => onFiltersChange({
          minRent: null,
          maxRent: null,
          minNetCost: null,
          maxNetCost: null,
          bedrooms: null,
          bathrooms: null,
          parkingRequired: null,
          laundryType: null,
        })}
        style={{
          width: '100%',
          padding: '0.75rem',
          background: '#e74c3c',
          color: 'white',
          border: 'none',
          borderRadius: '4px',
          cursor: 'pointer',
          fontWeight: '500',
        }}
      >
        Clear Filters
      </button>
    </div>
  );
}

export default FiltersPanel;

