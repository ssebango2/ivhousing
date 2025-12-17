import React, { useState, useEffect } from 'react';
import { adminAPI, listingsAPI } from '../services/api';
import ListingCard from './ListingCard';

function AdminPanel() {
  const [lowConfidenceListings, setLowConfidenceListings] = useState([]);
  const [selectedListing, setSelectedListing] = useState(null);
  const [correctionForm, setCorrectionForm] = useState({
    fieldName: '',
    correctedValue: '',
    reason: '',
    correctedBy: 'admin',
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadLowConfidenceListings();
  }, []);

  const loadLowConfidenceListings = async () => {
    setLoading(true);
    try {
      const response = await adminAPI.getLowConfidenceListings(0.7);
      setLowConfidenceListings(response.data);
    } catch (error) {
      console.error('Error loading low confidence listings:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCorrection = async (e) => {
    e.preventDefault();
    if (!selectedListing || !correctionForm.fieldName || !correctionForm.correctedValue) {
      alert('Please fill in all required fields');
      return;
    }

    try {
      await adminAPI.correctField(
        selectedListing.id,
        correctionForm.fieldName,
        correctionForm.correctedValue,
        correctionForm.reason,
        correctionForm.correctedBy
      );
      alert('Correction saved successfully!');
      setCorrectionForm({
        fieldName: '',
        correctedValue: '',
        reason: '',
        correctedBy: 'admin',
      });
      setSelectedListing(null);
      loadLowConfidenceListings();
    } catch (error) {
      console.error('Error saving correction:', error);
      alert('Error saving correction');
    }
  };

  const getFieldOptions = (listing) => {
    if (!listing.extracted_fields) return [];
    return Object.keys(listing.extracted_fields);
  };

  return (
    <div className="admin-panel">
      <h1>Admin Review Panel</h1>
      
      <div style={{ marginBottom: '2rem' }}>
        <h2>Low Confidence Listings</h2>
        <p style={{ color: '#666' }}>
          These listings have extracted fields with confidence scores below 70%.
          Review and correct as needed.
        </p>
      </div>

      {loading ? (
        <p>Loading...</p>
      ) : lowConfidenceListings.length === 0 ? (
        <p>No low confidence listings found. Great job! 🎉</p>
      ) : (
        <div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
            <div>
              <h3>Listings Needing Review ({lowConfidenceListings.length})</h3>
              {lowConfidenceListings.map((listing) => (
                <div key={listing.id} style={{ marginBottom: '1rem' }}>
                  <ListingCard listing={listing} />
                  <button
                    onClick={() => setSelectedListing(listing)}
                    className="btn btn-primary"
                    style={{ marginTop: '0.5rem' }}
                  >
                    Review & Correct
                  </button>
                </div>
              ))}
            </div>

            {selectedListing && (
              <div>
                <h3>Correction Form</h3>
                <div className="correction-form">
                  <p><strong>Listing:</strong> {selectedListing.address || 'N/A'}</p>
                  
                  <form onSubmit={handleCorrection}>
                    <label>
                      Field to Correct:
                      <select
                        value={correctionForm.fieldName}
                        onChange={(e) => setCorrectionForm({ ...correctionForm, fieldName: e.target.value })}
                        required
                      >
                        <option value="">Select a field</option>
                        {getFieldOptions(selectedListing).map((field) => (
                          <option key={field} value={field}>
                            {field.replace('_', ' ')}
                            {selectedListing.extracted_fields[field]?.value && 
                              ` (current: ${selectedListing.extracted_fields[field].value})`
                            }
                          </option>
                        ))}
                      </select>
                    </label>

                    <label>
                      Corrected Value:
                      <input
                        type="text"
                        value={correctionForm.correctedValue}
                        onChange={(e) => setCorrectionForm({ ...correctionForm, correctedValue: e.target.value })}
                        required
                        placeholder="Enter corrected value"
                      />
                    </label>

                    <label>
                      Reason for Correction:
                      <textarea
                        value={correctionForm.reason}
                        onChange={(e) => setCorrectionForm({ ...correctionForm, reason: e.target.value })}
                        placeholder="Why is this correction needed?"
                        rows="3"
                      />
                    </label>

                    <label>
                      Corrected By:
                      <input
                        type="text"
                        value={correctionForm.correctedBy}
                        onChange={(e) => setCorrectionForm({ ...correctionForm, correctedBy: e.target.value })}
                        placeholder="Your name/ID"
                      />
                    </label>

                    <button type="submit">Save Correction</button>
                    <button
                      type="button"
                      onClick={() => {
                        setSelectedListing(null);
                        setCorrectionForm({
                          fieldName: '',
                          correctedValue: '',
                          reason: '',
                          correctedBy: 'admin',
                        });
                      }}
                      style={{
                        marginLeft: '1rem',
                        background: '#95a5a6',
                      }}
                    >
                      Cancel
                    </button>
                  </form>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default AdminPanel;

