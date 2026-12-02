import React, { useState } from 'react';
import { Text, TextInput, View } from 'react-native';
import { Card, Page, PrimaryButton, BodyText, Label, colors } from '../src/ui';

export default function Practical04({ onBack }) {
  const [name, setName] = useState('');
  const [message, setMessage] = useState('');
  return <Page number={4} title="TextInput, Button and State" onBack={onBack}>
    <Card><Label>QUICK GREETING</Label><BodyText>Enter your name and tap the button.</BodyText>
      <TextInput value={name} onChangeText={setName} placeholder="Your name" placeholderTextColor="#8793A5" style={input} accessibilityLabel="Your name" />
      <PrimaryButton title="Show greeting" onPress={() => setMessage(name.trim() ? `Welcome to React Native, ${name.trim()}!` : 'Please enter your name first.')} />
      {message ? <View style={{ backgroundColor: '#EAF8F1', padding: 14, borderRadius: 12 }}><Text style={{ color: colors.green, fontWeight: '800', fontSize: 14 }}>{message}</Text></View> : null}
    </Card>
  </Page>;
}

const input = { height: 50, borderWidth: 1, borderColor: colors.line, borderRadius: 12, paddingHorizontal: 14, color: colors.ink, backgroundColor: '#FBFCFF', fontSize: 14 };

