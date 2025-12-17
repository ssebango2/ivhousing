import React from 'react';
import { Link } from 'react-router-dom';

function ListingCard({ listing, onClose }) {
  const getConfidenceBadge = (confidence) => {
    if (!confidence) return null;
    let className = 'confidence-badge ';
    if (confidence >= 0.8) className += 'confidence-high';
    else if (confidence >= 0.6) className += 'confidence-medium';
    else className += 'confidence-low';
    
    return <span className={className}>{(confidence * 100).toFixed(0)}%</span>;
  };

  const getFieldValue = (fieldName) => {
    if (!listing.extracted_fields || !listing.extracted_fields[fieldName]) {
      return null;
    }
    const field = listing.extracted_fields[fieldName];
    return typeof field === 'object' ? field.value : field;
  };

  const getFieldConfidence = (fieldName) => {
    if (!listing.extracted_fields || !listing.extracted_fields[fieldName]) {
      return null;
    }
    const field = listing.extracted_fields[fieldName];
    return typeof field === 'object' ? field.confidence : null;
  };

  return (
    <div className="listing-card" style={{ maxHeight: '400px', overflowY: 'auto' }}>
      {onClose && (
        <button
          onClick={onClose}
          style={{
            float: 'right',
            background: 'none',
            border: 'none',
            fontSize: '1.5rem',
            cursor: 'pointer',
            color: '#666',
          }}
        >
          ×
        </button>
      )}
      <Link to={`/listing/${listing.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
        <h3>{listing.address || 'Address not available'}</h3>
        {listing.base_rent && (
          <div className="price">${listing.base_rent.toLocaleString()}/mo</div>
        )}
        {listing.net_monthly_cost && (
          <div className="net-cost">
            Net: ${listing.net_monthly_cost.toLocaleString()}/mo
          </div>
        )}
        <div className="details">
          {listing.bedrooms && <span>{listing.bedrooms} bed</span>}
          {listing.bathrooms && <span>{listing.bathrooms} bath</span>}
        </div>
        {getFieldValue('parking') && (
          <div className="details">
            Parking: {getFieldValue('parking')}
            {getConfidenceBadge(getFieldConfidence('parking'))}
          </div>
        )}
        {getFieldValue('laundry') && (
          <div className="details">
            Laundry: {getFieldValue('laundry')}
            {getConfidenceBadge(getFieldConfidence('laundry'))}
          </div>
        )}
        {listing.source_url && (
          <div style={{ marginTop: '0.5rem', fontSize: '0.85rem' }}>
            <a href={listing.source_url} target="_blank" rel="noopener noreferrer">
              View Source →
            </a>
          </div>
        )}
      </Link>
    </div>
  );
}

export default ListingCard;

