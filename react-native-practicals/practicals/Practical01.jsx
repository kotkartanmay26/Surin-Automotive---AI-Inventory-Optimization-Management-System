import React from 'react';
import { Image, Text, View } from 'react-native';
import { Card, Page, BodyText, Label, styles, colors } from '../src/ui';

export default function Practical01({ onBack }) {
  return <Page number={1} title="Student Profile" onBack={onBack}>
    <Card style={{ alignItems: 'center', paddingVertical: 25 }}>
      <Image source={require('../assets/student-avatar.png')} style={{ width: 118, height: 118, borderRadius: 59, marginBottom: 8 }} />
      <Text style={{ color: colors.ink, fontSize: 21, fontWeight: '900' }}>Aarav Sharma</Text>
      <Text style={{ color: colors.blue, fontSize: 13, fontWeight: '700', marginTop: 4 }}>B.Sc. Computer Science</Text>
    </Card>
    <Card><Label>STUDENT DETAILS</Label><BodyText>Roll No.  24CS018</BodyText><BodyText>Year  Second Year</BodyText><BodyText>College  Northview College</BodyText></Card>
    <BodyText>Built with the core View, Text and Image components.</BodyText>
  </Page>;
}

