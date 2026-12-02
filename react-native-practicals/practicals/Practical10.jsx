import React, { useEffect, useState } from 'react';
import { ActivityIndicator, FlatList, Text, View } from 'react-native';
import { Card, Page, BodyText, Label, Info, colors } from '../src/ui';

export default function Practical10({ onBack }) {
  const [items, setItems] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    const controller = new AbortController();
    fetch('https://jsonplaceholder.typicode.com/users', { signal: controller.signal })
      .then(response => { if (!response.ok) throw new Error(`HTTP ${response.status}`); return response.json(); })
      .then(json => { setItems(json); setLoading(false); })
      .catch(err => { if (err.name !== 'AbortError') { setError(err.message); setLoading(false); } });
    return () => controller.abort();
  }, []);
  return <Page number={10} title="JSON Records with FlatList" onBack={onBack} scroll={false}>
    <View style={{ flex: 1, padding: 18, gap: 10 }}><Card><Label>STUDENT DIRECTORY</Label><BodyText>Records retrieved from a JSON API.</BodyText></Card>
      {loading ? <ActivityIndicator color={colors.blue} style={{ marginTop: 30 }} /> : null}
      {error ? <Info title="Could not load records" tone="red">{error}</Info> : null}
      <FlatList data={items} keyExtractor={item => String(item.id)} contentContainerStyle={{ gap: 9, paddingBottom: 22 }} renderItem={({ item, index }) => (
        <Card style={{ flexDirection: 'row', alignItems: 'center', padding: 13 }}><View style={avatar}><Text style={{ color: colors.blue, fontWeight: '900' }}>{item.name?.split(' ').map(part => part[0]).slice(0,2).join('')}</Text></View><View style={{ flex: 1 }}><Text style={{ color: colors.ink, fontWeight: '800', fontSize: 13 }}>{item.name}</Text><Text style={{ color: colors.muted, fontSize: 11, marginTop: 3 }}>{item.email}</Text></View><Text style={{ color: colors.muted, fontSize: 11 }}>#{index + 1}</Text></Card>
      )} />
    </View>
  </Page>;
}
const avatar = { width: 38, height: 38, borderRadius: 13, alignItems: 'center', justifyContent: 'center', backgroundColor: '#EEF3FF', marginRight: 10 };

