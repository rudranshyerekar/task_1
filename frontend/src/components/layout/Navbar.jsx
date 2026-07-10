import React from 'react';
import { NavLink } from 'react-router-dom';
import { Bot, LineChart, Users, Menu } from 'lucide-react';
import { Button } from '../ui/Button';
import './Navbar.css';

export const Navbar = () => {
  return (
    <header className="navbar">
      <div className="container navbar-container">
        {/* Brand */}
        <NavLink to="/" className="navbar-brand">
          <Bot className="navbar-brand-icon" size={24} />
          <span>AI-First CRM</span>
        </NavLink>

        {/* Navigation - Desktop */}
        <nav className="navbar-nav">
          <NavLink 
            to="/" 
            className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
            end
          >
            Dashboard
          </NavLink>
          <NavLink 
            to="/log-interaction" 
            className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
          >
            Log Interaction
          </NavLink>
          <NavLink 
            to="/hcps" 
            className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
          >
            HCP Directory
          </NavLink>
        </nav>

        {/* Actions */}
        <div className="navbar-actions">
          <div className="rep-profile">
            <div className="rep-avatar">RS</div>
            <span>Rudransh Yerekar</span>
          </div>
          <Button variant="ghost" size="icon" className="mobile-menu-btn" aria-label="Menu">
            <Menu size={20} />
          </Button>
        </div>
      </div>
    </header>
  );
};
