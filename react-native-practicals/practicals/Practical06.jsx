import React, { useState } from 'react';
import { Text, View } from 'react-native';
import { Card, Page, PrimaryButton, SecondaryButton, Stat, BodyText, Label, colors } from '../src/ui';

export default function Practical06({ onBack }) {
  const [attended, setAttended] = useState(21);
  const total = 30;
  return <Page number={6} title="Course Attendance Counter" onBack={onBack}>
    <Card><Label>CS204 · MOBILE APP DEVELOPMENT</Label><BodyText>Lecture 08 · 02 December 2026</BodyText>
      <View style={{ flexDirection: 'row', gap: 10 }}><Stat label="Present" value={attended} /><Stat label="Absent" value={total - attended} /><Stat label="Total" value={total} /></View>
      <Text style={{ color: colors.ink, textAlign: 'center', fontSize: 13, fontWeight: '800' }}>Attendance marked: {Math.round(attended / total * 100)}%</Text>
      <PrimaryButton title="＋  Add attendance" onPress={() => setAttended(n => Math.min(total, n + 1))} disabled={attended === total} />
      <SecondaryButton title="Reset today's count" onPress={() => setAttended(21)} />
    </Card>
  </Page>;
}

