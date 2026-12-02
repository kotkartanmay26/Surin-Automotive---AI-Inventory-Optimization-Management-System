import React, { useEffect, useState } from 'react';
import { Switch, Text, TextInput, View } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Card, Page, PrimaryButton, BodyText, Label, Info, colors } from '../src/ui';

export const USER_STORAGE_KEY = 'rn-practical-student-profile-v1';

export default function Practical15({ onBack }) {
  const [name, setName] = useState('Aarav Sharma');
  const [darkMode, setDarkMode] = useState(false);
  const [notifications, setNotifications] = useState(true);
  const [saved, setSaved] = useState(false);
  useEffect(() => { AsyncStorage.getItem(USER_STORAGE_KEY).then(raw => { if (raw) { const value = JSON.parse(raw); setName(value.name || 'Aarav Sharma'); setDarkMode(!!value.darkMode); setNotifications(value.notifications !== false); } }).catch(() => {}); }, []);
  const save = async () => {
    await AsyncStorage.setItem(USER_STORAGE_KEY, JSON.stringify({ name, darkMode, notifications }));
    setSaved(true);
  };
  return <Page number={15} title="Save Preferences with AsyncStorage" onBack={onBack}>
    <Card><Label>MY PREFERENCES</Label><BodyText>Saved on this device using AsyncStorage.</BodyText>
      <Text style={fieldLabel}>Student name</Text><TextInput value={name} onChangeText={value => { setName(value); setSaved(false); }} style={input} />
      <Preference label="Dark appearance" value={darkMode} onChange={setDarkMode} />
      <Preference label="Course notifications" value={notifications} onChange={setNotifications} />
      <PrimaryButton title="Save preferences" onPress={save} />
      {saved ? <Info title="Saved on this device" tone="green">Your preferences are ready to retrieve in Practical 16.</Info> : null}
    </Card>
  </Page>;
}

function Preference({ label, value, onChange }) {
  return <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingVertical: 10, borderBottomWidth: 1, borderColor: '#EEF1F6' }}><Text style={{ color: colors.ink, fontWeight: '700', fontSize: 13 }}>{label}</Text><Switch value={value} onValueChange={onChange} trackColor={{ true: colors.blue, false: '#CBD2DF' }} /></View>;
}
const fieldLabel = { color: colors.muted, fontWeight: '700', fontSize: 12, marginBottom: -5 };
const input = { height: 48, borderWidth: 1, borderColor: colors.line, borderRadius: 12, paddingHorizontal: 13, color: colors.ink, backgroundColor: '#FBFCFF' };

