import React, { useState } from 'react';
import { SafeAreaView, ScrollView, StatusBar, StyleSheet, Text, Pressable, View } from 'react-native';
import Practical01 from './practicals/Practical01';
import Practical02 from './practicals/Practical02';
import Practical03 from './practicals/Practical03';
import Practical04 from './practicals/Practical04';
import Practical05 from './practicals/Practical05';
import Practical06 from './practicals/Practical06';
import Practical07 from './practicals/Practical07';
import Practical08 from './practicals/Practical08';
import Practical09 from './practicals/Practical09';
import Practical10 from './practicals/Practical10';
import Practical11 from './practicals/Practical11';
import Practical12 from './practicals/Practical12';
import Practical13 from './practicals/Practical13';
import Practical14 from './practicals/Practical14';
import Practical15 from './practicals/Practical15';
import Practical16 from './practicals/Practical16';
import Practical17 from './practicals/Practical17';
import Practical18 from './practicals/Practical18';
import { colors, styles } from './src/ui';

export const practicals = [
  ['Student Profile', Practical01], ['Reusable Component with Props', Practical02],
  ['Attendance Counter with useState', Practical03], ['TextInput, Button and State', Practical04],
  ['Dynamic Course List with ScrollView', Practical05], ['Course Attendance Counter', Practical06],
  ['Bottom Tab Navigation', Practical07], ['Two-Screen Navigation', Practical08],
  ['Fetch Data with fetch()', Practical09], ['JSON Records with FlatList', Practical10],
  ['Fade-in Animation', Practical11], ['Replayable Button Animation', Practical12],
  ['Posts with FlatList', Practical13], ['API Loading and Error Handling', Practical14],
  ['Save Preferences with AsyncStorage', Practical15], ['Retrieve Stored User Data', Practical16],
  ['Expo Camera Permission', Practical17], ['Capture and Display Photo', Practical18],
];

function Home({ onOpen }) {
  return (
    <View style={home.container}>
      <ScrollView contentContainerStyle={home.content}>
        <View style={home.hero}>
          <Text style={home.eyebrow}>COLLEGE PRACTICAL EXAM · 2026</Text>
          <Text style={home.title}>React Native{ '\n' }Practical Lab</Text>
          <Text style={home.copy}>18 hands-on examples, each in its own screen. Tap any practical to open it.</Text>
          <View style={home.count}><Text style={home.countNum}>18</Text><Text style={home.countLabel}>PRACTICALS</Text></View>
        </View>
        <Text style={home.section}>ALL PRACTICALS</Text>
        <View style={home.grid}>
          {practicals.map(([title], index) => (
            <Pressable key={title} onPress={() => onOpen(index + 1)} style={({ pressed }) => [home.tile, pressed && { opacity: 0.72 }]}>
              <Text style={home.tileNum}>{String(index + 1).padStart(2, '0')}</Text>
              <Text style={home.tileTitle}>{title}</Text>
              <Text style={home.arrow}>Open  ›</Text>
            </Pressable>
          ))}
        </View>
        <Text style={home.footer}>Expo Go compatible · API examples use JSONPlaceholder</Text>
      </ScrollView>
    </View>
  );
}

export default function App() {
  const queryId = typeof window !== 'undefined' ? Number(new URLSearchParams(window.location.search).get('p') || 0) : 0;
  const [active, setActive] = useState(Number.isInteger(queryId) && queryId >= 1 && queryId <= 18 ? queryId : 0);
  const ActiveScreen = active ? practicals[active - 1][1] : null;
  return (
    <SafeAreaView style={app.safe}>
      <StatusBar barStyle="dark-content" backgroundColor={colors.bg} />
      {ActiveScreen ? <ActiveScreen onBack={() => setActive(0)} /> : <Home onOpen={setActive} />}
    </SafeAreaView>
  );
}

const app = StyleSheet.create({ safe: { flex: 1, backgroundColor: colors.bg } });
const home = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.bg }, content: { padding: 18, paddingBottom: 38, width: '100%', maxWidth: 680, alignSelf: 'center' },
  hero: { backgroundColor: colors.ink, padding: 22, borderRadius: 22, gap: 12, marginBottom: 21 },
  eyebrow: { color: '#9FB8FF', letterSpacing: 1.2, fontSize: 10, fontWeight: '900' }, title: { color: 'white', fontSize: 30, lineHeight: 36, fontWeight: '900' },
  copy: { color: '#CED7E8', fontSize: 13, lineHeight: 19, maxWidth: 300 }, count: { position: 'absolute', right: 20, bottom: 20, backgroundColor: '#284A91', width: 70, height: 70, borderRadius: 18, alignItems: 'center', justifyContent: 'center' },
  countNum: { color: 'white', fontSize: 26, fontWeight: '900' }, countLabel: { color: '#D2DDFA', fontSize: 8, fontWeight: '800', letterSpacing: 1 },
  section: { color: colors.muted, fontWeight: '900', letterSpacing: 1, fontSize: 11, marginBottom: 11 }, grid: { flexDirection: 'row', flexWrap: 'wrap', gap: 10 },
  tile: { backgroundColor: colors.card, borderColor: colors.line, borderWidth: 1, borderRadius: 15, padding: 13, width: '48%', minHeight: 114, gap: 6 },
  tileNum: { color: colors.blue, fontSize: 10, fontWeight: '900', letterSpacing: 1 }, tileTitle: { color: colors.ink, fontSize: 13, lineHeight: 17, fontWeight: '800', flex: 1 },
  arrow: { color: colors.blue, fontSize: 11, fontWeight: '800', alignSelf: 'flex-end' }, footer: { color: colors.muted, textAlign: 'center', fontSize: 11, marginTop: 22 },
});
