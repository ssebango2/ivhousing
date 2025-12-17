import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import MapView from './components/MapView';
import ListingList from './components/ListingList';
import ListingDetail from './components/ListingDetail';
import AdminPanel from './components/AdminPanel';
import './App.css';

function App() {
  return (
    <Router>
      <div className="App">
        <nav className="navbar">
          <div className="nav-container">
            <Link to="/" className="nav-logo">
              IV Housing Platform
            </Link>
            <div className="nav-links">
              <Link to="/">Map</Link>
              <Link to="/list">List</Link>
              <Link to="/admin">Admin</Link>
            </div>
          </div>
        </nav>

        <Routes>
          <Route path="/" element={<MapView />} />
          <Route path="/list" element={<ListingList />} />
          <Route path="/listing/:id" element={<ListingDetail />} />
          <Route path="/admin" element={<AdminPanel />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

