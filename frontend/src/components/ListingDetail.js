import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { listingsAPI } from '../services/api';

function ListingDetail() {
  const { id } = useParams();
  const [listing, setListing] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadListing();
  }, [id]);

  const loadListing = async () => {
    try {
      const response = await listingsAPI.getById(id);
      setListing(response.data);
    } catch (error) {
      console.error('Error loading listing:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="listing-detail"><p>Loading...</p></div>;
  }

  if (!listing) {
    return <div className="listing-detail"><p>Listing not found</p></div>;
  }

  const getFieldValue = (fieldName) => {
    if (!listing.extracted_fields || !listing.extracted_fields[fieldName]) {
      return null;
    }
    const field = listing.extracted_fields[fieldName];
    return typeof field === 'object' ? field.value : field;
  };

  const getFieldEvidence = (fieldName) => {
    if (!listing.extracted_fields || !listing.extracted_fields[fieldName]) {
      return null;
    }
    const field = listing.extracted_fields[fieldName];
    return typeof field === 'object' ? field.evidence : null;
  };

  const getFieldConfidence = (fieldName) => {
    if (!listing.extracted_fields || !listing.extracted_fields[fieldName]) {
      return null;
    }
    const field = listing.extracted_fields[fieldName];
    return typeof field === 'object' ? field.confidence : null;
  };

  const formatFieldValue = (fieldName, value) => {
    if (value === null || value === undefined) return 'Unknown';
    
    if (fieldName === 'rent' || fieldName === 'parking_cost' || fieldName === 'deposit') {
      return `$${Number(value).toLocaleString()}`;
    }
    
    if (fieldName === 'utilities') {
      const mapping = {
        'included': 'Included',
        'not_included': 'Not Included',
        'partial': 'Partially Included',
      };
      return mapping[value] || value;
    }
    
    if (fieldName === 'parking') {
      const mapping = {
        'available': 'Available',
        'street': 'Street Parking',
        'garage': 'Garage',
        'covered': 'Covered Parking',
        'assigned': 'Assigned Parking',
        'none': 'No Parking',
      };
      return mapping[value] || value;
    }
    
    if (fieldName === 'laundry') {
      const mapping = {
        'in_unit': 'In-Unit',
        'shared': 'Shared',
        'none': 'None',
      };
      return mapping[value] || value;
    }
    
    if (fieldName === 'pet_policy') {
      const mapping = {
        'pets_allowed': 'Pets Allowed',
        'no_pets': 'No Pets',
      };
      return mapping[value] || value;
    }
    
    return String(value);
  };

  return (
    <div className="listing-detail">
      <Link to="/list" style={{ color: '#3498db', textDecoration: 'none' }}>
        ← Back to List
      </Link>
      
      <h1>{listing.address || 'Address not available'}</h1>
      
      <div className="price-section">
        <h2>${listing.base_rent?.toLocaleString() || 'N/A'}/month</h2>
        {listing.net_monthly_cost && (
          <div>
            <strong>Net Monthly Cost:</strong> ${listing.net_monthly_cost.toLocaleString()}
            {listing.estimated_utilities && (
              <span style={{ color: '#666', fontSize: '0.9rem', marginLeft: '1rem' }}>
                (includes estimated utilities: ${listing.estimated_utilities.toLocaleString()})
              </span>
            )}
          </div>
        )}
      </div>

      <div className="details" style={{ margin: '1.5rem 0' }}>
        {listing.bedrooms && <span><strong>Bedrooms:</strong> {listing.bedrooms}</span>}
        {listing.bathrooms && <span><strong>Bathrooms:</strong> {listing.bathrooms}</span>}
      </div>

      <div className="extracted-fields">
        <h2>Extracted Information</h2>
        {listing.extracted_fields && Object.keys(listing.extracted_fields).length > 0 ? (
          Object.entries(listing.extracted_fields).map(([fieldName, fieldData]) => {
            const value = typeof fieldData === 'object' ? fieldData.value : fieldData;
            const evidence = typeof fieldData === 'object' ? fieldData.evidence : null;
            const confidence = typeof fieldData === 'object' ? fieldData.confidence : null;
            
            if (value === null || value === undefined) return null;
            
            return (
              <div key={fieldName} className="field-item">
                <div className="field-name">
                  {fieldName.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                  {confidence && (
                    <span className={`confidence-badge ${
                      confidence >= 0.8 ? 'confidence-high' :
                      confidence >= 0.6 ? 'confidence-medium' : 'confidence-low'
                    }`} style={{ marginLeft: '0.5rem' }}>
                      {(confidence * 100).toFixed(0)}%
                    </span>
                  )}
                </div>
                <div className="field-value">{formatFieldValue(fieldName, value)}</div>
                {evidence && (
                  <div className="field-evidence">
                    <strong>Evidence:</strong> "{evidence}"
                  </div>
                )}
              </div>
            );
          })
        ) : (
          <p>No extracted information available.</p>
        )}
      </div>

      {listing.source_url && (
        <div style={{ marginTop: '2rem' }}>
          <a href={listing.source_url} target="_blank" rel="noopener noreferrer" className="btn btn-primary">
            View Original Source
          </a>
        </div>
      )}

      {listing.raw_text && (
        <div style={{ marginTop: '2rem', padding: '1.5rem', background: '#f8f9fa', borderRadius: '8px' }}>
          <h3>Original Text</h3>
          <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit', fontSize: '0.9rem' }}>
            {listing.raw_text}
          </pre>
        </div>
      )}
    </div>
  );
}

export default ListingDetail;

