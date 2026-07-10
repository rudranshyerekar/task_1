import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Sparkles, CheckCircle2, Circle, Lightbulb, Bot, RefreshCw } from 'lucide-react';
import {
  useGetInteractionQuery,
  useSummarizeInteractionMutation,
  useGetInteractionInsightsQuery,
  useUpdateFollowupStatusMutation,
} from '../store/api';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import './InteractionDetail.css';

export const InteractionDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { data: interaction, isLoading, isError } = useGetInteractionQuery(id);
  const { data: insights, isLoading: insightsLoading } = useGetInteractionInsightsQuery(id);
  const [summarize, { data: summaryData, isLoading: summarizing }] = useSummarizeInteractionMutation();
  const [updateFollowup] = useUpdateFollowupStatusMutation();

  if (isLoading) return (
    <div className="container" style={{ paddingTop: '3rem', color: 'var(--text-secondary)' }}>
      Loading interaction...
    </div>
  );

  if (isError || !interaction) return (
    <div className="container" style={{ paddingTop: '3rem', color: 'var(--warning-color)' }}>
      Interaction not found.
    </div>
  );

  const followups = interaction.follow_up_actions || [];

  const handleToggleFollowup = async (index) => {
    const current = followups[index];
    const currentStatus = typeof current === 'object' ? current.status : 'pending';
    const newStatus = currentStatus === 'completed' ? 'pending' : 'completed';
    await updateFollowup({ interactionId: id, index, status: newStatus });
  };

  return (
    <div className="container animate-slide-up" style={{ paddingTop: '2rem', maxWidth: '900px' }}>
      <button className="back-btn" onClick={() => navigate(-1)}>
        <ArrowLeft size={16} /> Back
      </button>

      {/* Header */}
      <div style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '0.5rem' }}>
          <span className="interaction-type-badge">{interaction.interaction_type}</span>
          <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
            {interaction.interaction_date}
            {interaction.interaction_time && ` at ${interaction.interaction_time}`}
          </span>
          {interaction.is_edited && (
            <span style={{ fontSize: '0.7rem', background: 'var(--bg-tertiary)', padding: '0.2rem 0.6rem', borderRadius: '1rem', color: 'var(--text-muted)' }}>Edited</span>
          )}
        </div>
        <h1 style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--text-primary)' }}>
          {interaction.hcp_name || 'Unknown HCP'}
        </h1>
        {interaction.hcp_specialty && (
          <p style={{ color: 'var(--accent-primary)', fontWeight: 500 }}>{interaction.hcp_specialty}</p>
        )}
      </div>

      <div className="detail-grid">
        {/* LEFT: Core Info */}
        <div className="detail-left">
          {/* Discussion Notes */}
          <Card glass style={{ marginBottom: '1.5rem' }}>
            <CardHeader><CardTitle style={{ fontSize: '1rem' }}>Key Discussion Points</CardTitle></CardHeader>
            <CardContent>
              <p style={{ color: 'var(--text-secondary)', lineHeight: 1.7, fontSize: '0.9375rem' }}>
                {interaction.key_discussion_points || 'No notes recorded.'}
              </p>
            </CardContent>
          </Card>

          {/* AI Call Summary */}
          <Card glass style={{ marginBottom: '1.5rem', borderColor: summaryData ? 'var(--accent-primary)' : 'var(--border-medium)' }}>
            <CardHeader style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>
              <CardTitle style={{ fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Sparkles size={16} color="var(--accent-primary)" /> AI Call Summary
              </CardTitle>
              <Button size="sm" variant="secondary" onClick={() => summarize(id)} disabled={summarizing}>
                {summarizing ? <><RefreshCw size={14} className="spin" /> Generating...</> : 'Generate'}
              </Button>
            </CardHeader>
            <CardContent>
              {summaryData ? (
                <p style={{ color: 'var(--text-primary)', lineHeight: 1.7, fontStyle: 'italic' }}>
                  "{summaryData.summary}"
                </p>
              ) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
                  Click "Generate" to get an AI-powered summary of this call.
                </p>
              )}
            </CardContent>
          </Card>

          {/* Follow-up Actions */}
          <Card glass>
            <CardHeader><CardTitle style={{ fontSize: '1rem' }}>Follow-up Actions</CardTitle></CardHeader>
            <CardContent>
              {followups.length === 0 ? (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>No follow-ups recorded.</p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  {followups.map((f, idx) => {
                    const action = typeof f === 'string' ? f : f.action;
                    const status = typeof f === 'object' ? f.status : 'pending';
                    const isDone = status === 'completed';
                    return (
                      <div
                        key={idx}
                        className={`followup-row ${isDone ? 'done' : ''}`}
                        onClick={() => handleToggleFollowup(idx)}
                      >
                        {isDone
                          ? <CheckCircle2 size={18} color="var(--success-color)" />
                          : <Circle size={18} color="var(--text-muted)" />
                        }
                        <span style={{ textDecoration: isDone ? 'line-through' : 'none', color: isDone ? 'var(--text-muted)' : 'var(--text-primary)' }}>
                          {action}
                        </span>
                        {typeof f === 'object' && f.due_date && (
                          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginLeft: 'auto' }}>
                            Due: {f.due_date}
                          </span>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* RIGHT: Sidebar */}
        <div className="detail-right">
          {/* Sentiment */}
          {interaction.hcp_sentiment && (
            <Card glass style={{ marginBottom: '1.5rem' }}>
              <CardContent style={{ paddingTop: '1.25rem' }}>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.5rem', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em' }}>HCP Sentiment</div>
                <div style={{ fontSize: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', color: interaction.hcp_sentiment === 'positive' ? 'var(--success-color)' : interaction.hcp_sentiment === 'negative' ? 'var(--warning-color)' : 'var(--text-secondary)' }}>
                  {interaction.hcp_sentiment === 'positive' ? '😊' : interaction.hcp_sentiment === 'negative' ? '😠' : '😐'}
                  <span style={{ fontWeight: 600, fontSize: '1rem', textTransform: 'capitalize' }}>{interaction.hcp_sentiment}</span>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Products */}
          {interaction.products_discussed?.length > 0 && (
            <Card glass style={{ marginBottom: '1.5rem' }}>
              <CardHeader><CardTitle style={{ fontSize: '0.9rem' }}>Products Discussed</CardTitle></CardHeader>
              <CardContent>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                  {interaction.products_discussed.map((p, i) => (
                    <span key={i} className="chip">
                      {typeof p === 'string' ? p : p.product_name || JSON.stringify(p)}
                    </span>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Samples */}
          {interaction.samples_distributed?.length > 0 && (
            <Card glass style={{ marginBottom: '1.5rem' }}>
              <CardHeader><CardTitle style={{ fontSize: '0.9rem' }}>Samples Distributed</CardTitle></CardHeader>
              <CardContent>
                {interaction.samples_distributed.map((s, i) => (
                  <div key={i} style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', padding: '0.25rem 0' }}>
                    {typeof s === 'string' ? s : `${s.product_name} × ${s.quantity || 1}`}
                  </div>
                ))}
              </CardContent>
            </Card>
          )}

          {/* Next Best Action */}
          <Card glass style={{ borderColor: 'var(--accent-primary)' }}>
            <CardHeader>
              <CardTitle style={{ fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Lightbulb size={15} color="var(--accent-primary)" /> Next Best Action
              </CardTitle>
            </CardHeader>
            <CardContent>
              {insightsLoading ? (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>Loading suggestions...</p>
              ) : insights?.suggestions?.length > 0 ? (
                <ul style={{ margin: 0, padding: 0, listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  {insights.suggestions.map((s, i) => (
                    <li key={i} style={{ fontSize: '0.875rem', color: 'var(--text-primary)', display: 'flex', gap: '0.5rem', alignItems: 'flex-start' }}>
                      <Bot size={14} color="var(--accent-primary)" style={{ marginTop: 2, flexShrink: 0 }} />
                      {s}
                    </li>
                  ))}
                </ul>
              ) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>No suggestions available.</p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};
