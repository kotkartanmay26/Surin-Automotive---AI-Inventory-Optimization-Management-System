import React, { useEffect, useState } from 'react';
import { ActivityIndicator, Text, View } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { USER_STORAGE_KEY } from './Practical15';
import { Card, Page, SecondaryButton, BodyText, Label, Info, colors } from '../src/ui';

export default function Practical16({ onBack }) {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');
  const load = async () => {
    setLoading(true); setMessage('');
    try { const raw = await AsyncStorage.getItem(USER_STORAGE_KEY); setProfile(raw ? JSON.parse(raw) : null); if (!raw) setMessage('No profile is saved yet. Save preferences in Practical 15 first.'); }
    catch (error) { setMessage(`Could not read device storage: ${error.message}`); }
    finally { setLoading(false); }
  };
  useEffect(() => { load(); }, []);
  return <Page number={16} title="Retrieve Stored User Data" onBack={onBack}>
    <Card><Label>DEVICE STORAGE</Label><BodyText>Read the previously saved AsyncStorage profile.</BodyText>
      {loading ? <ActivityIndicator color={colors.blue} /> : null}
      {!loading && profile ? <View style={{ alignItems: 'center', backgroundColor: '#F4F7FC', borderRadius: 14, padding: 18, gap: 8 }}><Text style={{ fontSize: 42 }}>👋</Text><Text style={{ color: colors.ink, fontWeight: '900', fontSize: 19 }}>{profile.name}</Text><Text style={row}>Dark appearance  <Text style={profile.darkMode ? yes : no}>{profile.darkMode ? 'On' : 'Off'}</Text></Text><Text style={row}>Notifications  <Text style={profile.notifications ? yes : no}>{profile.notifications ? 'On' : 'Off'}</Text></Text></View> : null}
      {!loading && message ? <Info title="Storage status" tone={profile ? 'red' : 'blue'}>{message}</Info> : null}
      <SecondaryButton title="↻  Read storage again" onPress={load} />
    </Card>
  </Page>;
}
const row = { color: colors.muted, fontSize: 13 };
const yes = { color: colors.green, fontWeight: '900' };
const no = { color: colors.muted, fontWeight: '900' };

