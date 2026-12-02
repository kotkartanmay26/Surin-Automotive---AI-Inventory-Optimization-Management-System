import React, { useState } from 'react';
import { Text, View } from 'react-native';
import { Card, Page, PrimaryButton, SecondaryButton, Stat, BodyText, Label, styles, colors } from '../src/ui';

export default function Practical03({ onBack }) {
  const [present, setPresent] = useState(18);
  const [total] = useState(24);
  return <Page number={3} title="Attendance Counter with useState" onBack={onBack}>
    <Card><Label>CLASS ATTENDANCE</Label><BodyText>Update today's present student count.</BodyText>
      <View style={{ flexDirection: 'row', gap: 10 }}><Stat label="Present" value={present} /><Stat label="Absent" value={total - present} /><Stat label="Class total" value={total} /></View>
      <Text style={{ color: colors.blue, fontWeight: '900', fontSize: 34, textAlign: 'center', marginTop: 4 }}>{Math.round((present / total) * 100)}%</Text>
      <PrimaryButton title="＋  Mark one present" onPress={() => setPresent(v => Math.min(total, v + 1))} disabled={present === total} />
      <SecondaryButton title="−  Undo one" onPress={() => setPresent(v => Math.max(0, v - 1))} />
    </Card>
    <BodyText>Attendance is held in component state and updates immediately.</BodyText>
  </Page>;
}

