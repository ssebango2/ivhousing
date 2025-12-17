import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const listingsAPI = {
  getAll: () => api.get('/api/listings/'),
  getById: (id) => api.get(`/api/listings/${id}`),
  create: (data) => api.post('/api/listings/', data),
  delete: (id) => api.delete(`/api/listings/${id}`),
};

export const searchAPI = {
  search: (params) => api.get('/api/search/', { params }),
  getMapListings: (bounds) => api.get('/api/search/map', {
    params: {
      north: bounds.north,
      south: bounds.south,
      east: bounds.east,
      west: bounds.west,
    },
  }),
};

export const ingestionAPI = {
  ingestFromURL: (url, address) => api.post('/api/ingestion/url', { url, address }),
  ingestFromText: (text, sourceUrl, sourceType, address) =>
    api.post('/api/ingestion/text', {
      text,
      source_url: sourceUrl,
      source_type: sourceType,
      address,
    }),
};

export const adminAPI = {
  correctField: (listingId, fieldName, correctedValue, reason, correctedBy) =>
    api.post(`/api/admin/listings/${listingId}/correct`, {
      field_name: fieldName,
      corrected_value: correctedValue,
      correction_reason: reason,
      corrected_by: correctedBy,
    }),
  getExtractionLogs: (listingId) => api.get(`/api/admin/listings/${listingId}/extractions`),
  getCorrections: (listingId) => api.get(`/api/admin/listings/${listingId}/corrections`),
  getLowConfidenceListings: (minConfidence) =>
    api.get('/api/admin/listings/low-confidence', {
      params: { min_confidence: minConfidence },
    }),
};

export default api;

