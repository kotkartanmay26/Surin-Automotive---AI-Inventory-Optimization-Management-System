import React, { useEffect, useState } from 'react';
import { ActivityIndicator, FlatList, Text, View } from 'react-native';
import { Card, Page, BodyText, Label, Info, colors } from '../src/ui';

export default function Practical13({ onBack }) {
  const [posts, setPosts] = useState([]);
  const [error, setError] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    fetch('https://jsonplaceholder.typicode.com/posts?_limit=10', { signal: controller.signal })
      .then(response => { if (!response.ok) throw new Error(`HTTP ${response.status}`); return response.json(); })
      .then(setPosts).catch(err => { if (err.name !== 'AbortError') setError(err.message); });
    return () => controller.abort();
  }, []);
  return <Page number={13} title="Posts with FlatList" onBack={onBack} scroll={false}>
    <View style={{ flex: 1, padding: 18, gap: 10 }}><Card><Label>RECENT POSTS</Label><BodyText>Titles fetched from JSONPlaceholder · GET /posts</BodyText></Card>
      {!posts.length && !error ? <ActivityIndicator color={colors.blue} style={{ marginTop: 20 }} /> : null}
      {error ? <Info title="Post request failed" tone="red">{error}</Info> : null}
      <FlatList data={posts} keyExtractor={item => String(item.id)} contentContainerStyle={{ gap: 9, paddingBottom: 20 }} renderItem={({ item }) => (
        <Card style={{ flexDirection: 'row', alignItems: 'flex-start', padding: 14, gap: 11 }}><View style={number}><Text style={{ color: colors.blue, fontSize: 11, fontWeight: '900' }}>{String(item.id).padStart(2,'0')}</Text></View><View style={{ flex: 1, gap: 5 }}><Text style={{ color: colors.ink, fontSize: 13, lineHeight: 18, fontWeight: '800', textTransform: 'capitalize' }}>{item.title}</Text><Text style={{ color: colors.muted, fontSize: 11, lineHeight: 16 }} numberOfLines={2}>{item.body}</Text></View></Card>
      )} />
    </View>
  </Page>;
}
const number = { backgroundColor: '#EEF3FF', borderRadius: 10, paddingHorizontal: 8, paddingVertical: 6 };

