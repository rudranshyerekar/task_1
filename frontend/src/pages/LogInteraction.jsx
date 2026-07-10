import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { MessageSquare, FileText, CheckCircle2 } from 'lucide-react';
import { Card, CardContent } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input, Select, Textarea } from '../components/ui/FormControls';
import { ChatInterface } from '../components/Chat/ChatInterface';
import {
  useGetHCPsQuery,
  useGetProductsQuery,
  useCreateInteractionMutation
} from '../store/api';
import { setField, toggleMode, resetDraft } from '../store/interactionDraftSlice';
import './LogInteraction.css';

export const LogInteraction = () => {
  const [searchParams] = useSearchParams();
  const dispatch = useDispatch();

  // Local UI states
  const [success, setSuccess] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // RTK Query API Hooks
  const { data: hcps, isLoading: hcpsLoading } = useGetHCPsQuery();
  const { data: products, isLoading: productsLoading } = useGetProductsQuery();
  const [createInteraction] = useCreateInteractionMutation();

  // Redux Draft State
  const draft = useSelector(state => state.interactionDraft);
  const isFormMode = draft.raw_input_mode === 'form';

  // Set mode based on URL query param initially
  useEffect(() => {
    const urlMode = searchParams.get('mode');
    if (urlMode === 'form' && draft.raw_input_mode !== 'form') {
      dispatch(toggleMode());
    }
  }, [searchParams, dispatch, draft.raw_input_mode]);

  const handleFieldChange = (field, value) => {
    dispatch(setField({ field, value }));
  };

  const handleProductToggle = (productName) => {
    const current = draft.products_discussed;
    if (current.includes(productName)) {
      handleFieldChange('products_discussed', current.filter(p => p !== productName));
    } else {
      handleFieldChange('products_discussed', [...current, productName]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);

    // Construct payload ensuring array bounds
    const payload = {
      hcp_id: draft.hcp_id || null,
      hcp_name: draft.hcp_name,
      interaction_type: draft.interaction_type,
      interaction_date: draft.interaction_date,
      interaction_time: draft.interaction_time || null,
      products_discussed: draft.products_discussed,
      hcp_sentiment: draft.hcp_sentiment || null,
      key_discussion_points: draft.key_discussion_points,
      materials_shared: draft.materials_shared || [],
      samples_distributed: draft.samples_distributed || [],
      follow_up_actions: draft.follow_up_actions.length > 0
        ? draft.follow_up_actions
        : [],
      raw_input_mode: draft.raw_input_mode
    };

    try {
      await createInteraction(payload).unwrap();
      setSuccess(true);
      dispatch(resetDraft());
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      console.error('Failed to log interaction', err);
      // In a production app, show a toast here.
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="log-page-container animate-fade-in">
      {/* <div className="log-page-header">
        <h1 className="log-page-title">Log Interaction</h1>
        <p className="log-page-subtitle">Record your visit details manually, or chat with the AI for assistance.</p>
      </div> */}

      {success && (
        <Card glass style={{ borderColor: 'var(--success-color)', marginBottom: '1.5rem' }}>
          <CardContent style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', color: 'var(--success-color)' }}>
            <CheckCircle2 size={24} />
            <span style={{ fontWeight: 600 }}>Interaction successfully logged!</span>
          </CardContent>
        </Card>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '2rem', alignItems: 'start' }}>

        {/* LEFT COMPONENT: The Interactive Draft Form */}
        <Card className="animate-slide-up">
          <CardContent>
            <form onSubmit={handleSubmit}>
              <div className="form-grid">
                <Input
                  label="HCP Name"
                  required
                  placeholder="Search or select HCP..."
                  value={draft.hcp_name || ''}
                  onChange={(e) => {
                    handleFieldChange('hcp_name', e.target.value);
                    // Clear the underlying ID since we are overriding manually
                    handleFieldChange('hcp_id', '');
                  }}
                />

                <Select
                  label="Interaction Type"
                  value={draft.interaction_type}
                  onChange={(e) => handleFieldChange('interaction_type', e.target.value)}
                >
                  <option value="meeting">Meeting</option>
                  <option value="email">Email</option>
                  <option value="call">Phone Call</option>
                </Select>
              </div>

              <div className="form-grid" style={{ marginTop: '1rem' }}>
                <Input
                  type="date"
                  label="Date"
                  value={draft.interaction_date}
                  onChange={(e) => handleFieldChange('interaction_date', e.target.value)}
                />

                <Input
                  type="time"
                  label="Time"
                  value={draft.interaction_time || ''}
                  onChange={(e) => handleFieldChange('interaction_time', e.target.value)}
                />
              </div>

              <div style={{ marginTop: '1.5rem' }}>
                <Input
                  label="Products Discussed"
                  placeholder="e.g. Cardivex, Neurozen (comma-separated)..."
                  value={(draft.products_discussed || []).join(', ')}
                  onChange={(e) => {
                    const val = e.target.value;
                    const arr = val.split(',').map(s => s.trim()).filter(Boolean);
                    handleFieldChange('products_discussed', arr);
                  }}
                />
              </div>

              <div style={{ marginTop: '1.5rem' }}>
                <Textarea
                  label="Topics Discussed"
                  placeholder="Enter key discussion points..."
                  value={draft.key_discussion_points}
                  onChange={(e) => handleFieldChange('key_discussion_points', e.target.value)}
                />
                <div style={{ fontSize: '0.75rem', color: 'var(--accent-primary)', marginTop: '-0.5rem', display: 'flex', alignItems: 'center', gap: '0.25rem', cursor: 'pointer' }}>
                  <span>🎙️ Summarize from Voice Note (Requires Consent)</span>
                </div>
              </div>

              <div style={{ marginTop: '1.5rem' }}>
                <Input
                  label="Materials Shared"
                  placeholder="e.g. Product Brochure (comma-separated)..."
                  value={(draft.materials_shared || []).join(', ')}
                  onChange={(e) => {
                    const val = e.target.value;
                    const arr = val.split(',').map(s => s.trim()).filter(Boolean);
                    handleFieldChange('materials_shared', arr);
                  }}
                />
              </div>

              <div style={{ marginTop: '1.5rem' }}>
                <Input
                  label="Samples Distributed"
                  placeholder="e.g. 2x Cardivex 10mg (comma-separated)..."
                  value={(draft.samples_distributed || []).join(', ')}
                  onChange={(e) => {
                    const val = e.target.value;
                    const arr = val.split(',').map(s => s.trim()).filter(Boolean);
                    handleFieldChange('samples_distributed', arr);
                  }}
                />
              </div>

              <div style={{ marginTop: '1.5rem', marginBottom: '2rem' }}>
                <h4 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
                  Observed/Inferred HCP Sentiment
                </h4>
                <div style={{ display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
                  <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem' }}>
                    <input type="radio" name="sentiment" value="positive" checked={draft.hcp_sentiment === 'positive'} onChange={() => handleFieldChange('hcp_sentiment', 'positive')} />
                    😊 Positive
                  </label>
                  <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem' }}>
                    <input type="radio" name="sentiment" value="neutral" checked={draft.hcp_sentiment === 'neutral'} onChange={() => handleFieldChange('hcp_sentiment', 'neutral')} />
                    😐 Neutral
                  </label>
                  <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem' }}>
                    <input type="radio" name="sentiment" value="negative" checked={draft.hcp_sentiment === 'negative'} onChange={() => handleFieldChange('hcp_sentiment', 'negative')} />
                    😠 Negative
                  </label>
                </div>
              </div>

              {/* Outcomes removed as it merges dynamically with topics */}

              <div style={{ marginTop: '1.5rem' }}>
                <Textarea
                  label="Follow-up Actions"
                  placeholder="Enter follow-up steps (Optional)..."
                  value={draft.follow_up_actions.join(', ')}
                  onChange={(e) => {
                    const val = e.target.value;
                    const arr = val.split(',').map(s => s.trim()).filter(Boolean);
                    handleFieldChange('follow_up_actions', arr);
                  }}
                />
              </div>

              <div style={{ marginTop: '2rem', display: 'flex', justifyContent: 'flex-end', gap: '1rem' }}>
                <Button type="button" variant="ghost" onClick={() => dispatch(resetDraft())}>
                  Clear Form
                </Button>
                <Button type="submit" disabled={isSubmitting || !(draft.hcp_id || draft.hcp_name)}>
                  {isSubmitting ? 'Saving...' : 'Log Interaction'}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* RIGHT COMPONENT: The Chat Interface */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', position: 'sticky', top: '6rem' }}>
          <h3 style={{ fontSize: '1.125rem', color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <MessageSquare size={18} color="var(--accent-primary)" />
            AI Assistant
          </h3>
          {/* <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
            Type your visit details naturally and I'll fill out the form for you!
          </p> */}
          <ChatInterface />
        </div>
      </div>
    </div>
  );
};
