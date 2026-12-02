import React, { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Text, View } from 'react-native';
import { Card, Page, PrimaryButton, SecondaryButton, BodyText, Label, Info, colors } from '../src/ui';

export default function Practical14({ onBack }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [record, setRecord] = useState(null);
  const request = useCallback(async (testError = false) => {
    setLoading(true); setError(''); setRecord(null);
    const url = testError ? 'https://jsonplaceholder.typicode.com/invalid-practicals-endpoint' : 'https://jsonplaceholder.typicode.com/posts/1';
    try {
      const response = await fetch(url);
      if (!response.ok) throw new Error(`Server replied with HTTP ${response.status}`);
      setRecord(await response.json());
    } catch (err) { setError(err.message || 'Network request failed.'); }
    finally { setLoading(false); }
  }, []);
  useEffect(() => { request(); }, [request]);
  return <Page number={14} title="API Loading and Error Handling" onBack={onBack}>
    <Card><Label>POST REQUEST STATUS</Label><BodyText>Loading, success and error states are handled separately.</BodyText>
      {loading ? <View style={{ alignItems: 'center', padding: 18, gap: 10 }}><ActivityIndicator color={colors.blue} size="large" /><BodyText>Loading post from server…</BodyText></View> : null}
      {error ? <Info title="Request error" tone="red">{error}</Info> : null}
      {record ? <Info title="Post loaded successfully" tone="green">#{record.id} · {record.title}</Info> : null}
      <PrimaryButton title="Retry successful request" onPress={() => request(false)} disabled={loading} />
      <SecondaryButton title="Test 404 error state" onPress={() => request(true)} />
    </Card>
  </Page>;
}

