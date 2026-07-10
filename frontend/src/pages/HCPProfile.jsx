import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft, Activity, MapPin, Star, Calendar,
  ChevronDown, ChevronUp, Lightbulb, Clock, Package
} from 'lucide-react';
import { useGetHcpInteractionsQuery } from '../store/api';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import './HCPProfile.css';

const sentimentColor = (s) => {
  if (s === 'positive') return 'var(--success-color)';
  if (s === 'negative') return 'var(--warning-color)';
  return 'var(--text-secondary)';
};

const sentimentEmoji = (s) => {
  if (s === 'positive') return '😊';
  if (s === 'negative') return '😠';
  return '😐';
};

export const HCPProfile = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { data, isLoading, isError } = useGetHcpInteractionsQuery(id);
  const [expandedId, setExpandedId] = useState(null);

  if (isLoading) return (
    <div className="container" style={{ paddingTop: '3rem', color: 'var(--text-secondary)' }}>
      Loading HCP profile...
    </div>
  );

  if (isError || !data) return (
    <div className="container" style={{ paddingTop: '3rem', color: 'var(--warning-color)' }}>
      Failed to load HCP profile.
    </div>
  );

  const { hcp, interactions } = data;

  return (
    <div className="container animate-slide-up" style={{ paddingTop: '2rem', maxWidth: '960px' }}>
      {/* Back Button */}
      <button className="back-btn" onClick={() => navigate('/hcps')}>
        <ArrowLeft size={16} /> Back to Directory
      </button>

      {/* HCP Header Card */}
      <Card glass style={{ marginBottom: '2rem' }}>
        <CardContent style={{ paddingTop: '1.5rem' }}>
          <div className="hcp-profile-header">
            <div className="hcp-avatar-large">
              {hcp.name.split(' ').map(n => n[0]).join('').slice(0, 2).toUpperCase()}
            </div>
            <div>
              <h1 className="hcp-profile-name">{hcp.name}</h1>
              <div className="hcp-profile-meta">
                <span><Activity size={14} /> {hcp.specialty || 'Unknown Specialty'}</span>
                <span><MapPin size={14} /> {hcp.hospital_affiliation || '—'}</span>
                {hcp.contact_preference && <span><Star size={14} /> Prefers {hcp.contact_preference}</span>}
                {hcp.tier && (
                  <span className="hcp-tier-badge">{hcp.tier}</span>
                )}
              </div>
            </div>
            <div className="hcp-stats-row">
              <div className="hcp-stat">
                <div className="hcp-stat-value">{interactions.length}</div>
                <div className="hcp-stat-label">Total Visits</div>
              </div>
              <div className="hcp-stat">
                <div className="hcp-stat-value" style={{ color: 'var(--success-color)' }}>
                  {interactions.filter(i => i.hcp_sentiment === 'positive').length}
                </div>
                <div className="hcp-stat-label">Positive</div>
              </div>
              <div className="hcp-stat">
                <div className="hcp-stat-value">
                  {interactions.reduce((acc, i) => acc + (i.follow_up_actions?.length || 0), 0)}
                </div>
                <div className="hcp-stat-label">Follow-ups</div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Interaction Timeline */}
      <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '1.25rem' }}>
        Interaction Timeline
      </h2>

      {interactions.length === 0 ? (
        <Card glass>
          <CardContent style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-secondary)' }}>
            No interactions logged yet with {hcp.name}.
          </CardContent>
        </Card>
      ) : (
        <div className="timeline">
          {interactions.map((interaction, idx) => (
            <div key={interaction.id} className="timeline-item">
              <div className="timeline-dot" style={{ background: sentimentColor(interaction.hcp_sentiment) }} />
              <div className="timeline-content">
                <Card
                  glass
                  style={{ cursor: 'pointer', transition: 'transform 0.2s' }}
                  onClick={() => setExpandedId(expandedId === interaction.id ? null : interaction.id)}
                >
                  <CardContent style={{ padding: '1rem 1.25rem' }}>
                    {/* Summary Row */}
                    <div className="timeline-card-header">
                      <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                          <span className="interaction-type-badge">{interaction.interaction_type}</span>
                          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                            <Calendar size={13} /> {interaction.interaction_date}
                            {interaction.interaction_time && <><Clock size={13} style={{ marginLeft: 6 }} /> {interaction.interaction_time}</>}
                          </span>
                        </div>
                        {interaction.key_discussion_points && (
                          <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.4rem', lineClamp: 2 }}>
                            {interaction.key_discussion_points.slice(0, 120)}{interaction.key_discussion_points.length > 120 ? '...' : ''}
                          </p>
                        )}
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                        <span style={{ fontSize: '1.25rem' }}>{sentimentEmoji(interaction.hcp_sentiment)}</span>
                        {expandedId === interaction.id ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                      </div>
                    </div>

                    {/* Expanded Details */}
                    {expandedId === interaction.id && (
                      <div className="timeline-expanded">
                        {interaction.products_discussed?.length > 0 && (
                          <div className="detail-section">
                            <div className="detail-label"><Package size={13} /> Products Discussed</div>
                            <div className="detail-chips">
                              {interaction.products_discussed.map((p, i) => (
                                <span key={i} className="chip">{typeof p === 'string' ? p : p.product_name || JSON.stringify(p)}</span>
                              ))}
                            </div>
                          </div>
                        )}
                        {interaction.materials_shared?.length > 0 && (
                          <div className="detail-section">
                            <div className="detail-label">Materials Shared</div>
                            <div className="detail-chips">
                              {interaction.materials_shared.map((m, i) => (
                                <span key={i} className="chip chip-secondary">{typeof m === 'string' ? m : m.material_name || JSON.stringify(m)}</span>
                              ))}
                            </div>
                          </div>
                        )}
                        {interaction.follow_up_actions?.length > 0 && (
                          <div className="detail-section">
                            <div className="detail-label">Follow-up Actions</div>
                            {interaction.follow_up_actions.map((f, i) => (
                              <div key={i} className={`followup-item ${typeof f === 'object' && f.status === 'completed' ? 'completed' : ''}`}>
                                ✓ {typeof f === 'string' ? f : f.action}
                              </div>
                            ))}
                          </div>
                        )}
                        <div style={{ marginTop: '1rem' }}>
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={(e) => { e.stopPropagation(); navigate(`/interactions/${interaction.id}`); }}
                          >
                            <Lightbulb size={14} /> View Full Details & AI Insights
                          </Button>
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
