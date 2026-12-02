import React, { useEffect, useState } from 'react';
import { ActivityIndicator, Text, View } from 'react-native';
import { Card, Page, BodyText, Label, Info, colors } from '../src/ui';

export default function Practical09({ onBack }) {
  const [state, setState] = useState({ loading: true, user: null, error: '' });
  useEffect(() => {
    const controller = new AbortController();
    fetch('https://jsonplaceholder.typicode.com/users/1', { signal: controller.signal })
      .then(response => { if (!response.ok) throw new Error(`HTTP ${response.status}`); return response.json(); })
      .then(user => setState({ loading: false, user, error: '' }))
      .catch(error => { if (error.name !== 'AbortError') setState({ loading: false, user: null, error: error.message }); });
    return () => controller.abort();
  }, []);
  return <Page number={9} title="Fetch Data with fetch()" onBack={onBack}>
    <Card><Label>PUBLIC REST API · JSONPLACEHOLDER</Label><BodyText>GET /users/1</BodyText>
      {state.loading ? <View style={{ alignItems: 'center', padding: 20, gap: 10 }}><ActivityIndicator color={colors.blue} /><BodyText>Fetching user profile…</BodyText></View> : null}
      {state.error ? <Info title="Request failed" tone="red">{state.error}. Check the connection and reload this practical.</Info> : null}
      {state.user ? <View style={profile}><Text style={{ fontSize: 40 }}>👨🏻‍🎓</Text><Text style={name}>{state.user.name}</Text><Text style={email}>{state.user.email}</Text><Text style={line}>Username  @{state.user.username}</Text><Text style={line}>Company  {state.user.company?.name}</Text><Text style={line}>Website  {state.user.website}</Text></View> : null}
    </Card>
  </Page>;
}

const profile = { backgroundColor: '#F4F7FC', borderRadius: 14, padding: 16, gap: 8, alignItems: 'center' };
const name = { color: colors.ink, fontSize: 19, fontWeight: '900' };
const email = { color: colors.blue, fontSize: 13, fontWeight: '700' };
const line = { color: colors.muted, fontSize: 12, alignSelf: 'stretch' };

