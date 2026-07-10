import React, { useState } from 'react';
import { MapPin, User, Star, Activity } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useGetHCPsQuery } from '../store/api';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../components/ui/Card';
import { Input } from '../components/ui/FormControls';

export const HCPDirectory = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const navigate = useNavigate();
  const { data: hcps, isLoading, isError } = useGetHCPsQuery(searchTerm || undefined);

  return (
    <div className="container animate-slide-up" style={{ paddingTop: '2rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <div>
          <h1 style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--text-primary)', marginBottom: '0.25rem' }}>HCP Directory</h1>
          <p style={{ color: 'var(--text-secondary)' }}>Search and manage Healthcare Professionals in your territory.</p>
        </div>
      </div>

      <div style={{ marginBottom: '2rem', maxWidth: '400px' }}>
        <Input 
          placeholder="Search by name (e.g., Sharma)..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      {isLoading && <div style={{ color: 'var(--text-secondary)' }}>Loading HCPs...</div>}
      {isError && <div style={{ color: 'var(--warning-color)' }}>Failed to load HCPs.</div>}

      {!isLoading && hcps && hcps.length === 0 && (
         <div style={{ padding: '3rem', textAlign: 'center', background: 'var(--bg-card)', borderRadius: '1rem', border: '1px solid var(--border-medium)' }}>
            <User size={48} color="var(--text-muted)" style={{ margin: '0 auto 1rem' }} />
            <h3 style={{ fontSize: '1.2rem', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>No HCPs found</h3>
            <p style={{ color: 'var(--text-secondary)' }}>Try adjusting your search criteria.</p>
         </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '1.5rem' }}>
        {hcps && hcps.map((hcp) => (
          <Card key={hcp.id} glass className="hcp-card" onClick={() => navigate(`/hcps/${hcp.id}`)} style={{ transition: 'transform 0.2s, box-shadow 0.2s', cursor: 'pointer' }}>
            <CardHeader style={{ paddingBottom: '1rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <CardTitle style={{ fontSize: '1.25rem', color: 'var(--text-primary)' }}>{hcp.name}</CardTitle>
                {hcp.tier === 'KOL' && (
                  <span style={{ 
                    fontSize: '0.7rem', padding: '0.2rem 0.5rem', borderRadius: '1rem', 
                    background: 'var(--accent-primary)', color: '#fff', fontWeight: 600, letterSpacing: '0.5px' 
                  }}>KOL</span>
                )}
              </div>
              <CardDescription style={{ color: 'var(--accent-primary)', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '0.4rem', marginTop: '0.25rem' }}>
                <Activity size={14} />
                {hcp.specialty}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', marginTop: '0.5rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                   <MapPin size={16} />
                   <span>{hcp.hospital_affiliation}</span>
                </div>
                {hcp.contact_preference && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                     <Star size={16} />
                     <span>Prefers {hcp.contact_preference}</span>
                  </div>
                )}
                {hcp.score !== undefined && (
                   <div style={{ marginTop: '0.5rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      Match score: {hcp.score}%
                   </div>
                )}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};
