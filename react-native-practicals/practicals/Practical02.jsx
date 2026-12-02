import React from 'react';
import { Text, View } from 'react-native';
import { Card, Page, BodyText, Label, Stat, styles, colors } from '../src/ui';

function StudentCard({ name, rollNo, course, year }) {
  return <Card style={{ borderTopWidth: 4, borderTopColor: colors.blue }}>
    <Text style={{ fontSize: 34 }}>🎓</Text><Label>{name}</Label>
    <BodyText>Roll No. {rollNo}</BodyText><BodyText>{course} · {year}</BodyText>
  </Card>;
}

export default function Practical02({ onBack }) {
  return <Page number={2} title="Reusable Component with Props" onBack={onBack}>
    <BodyText>One StudentCard component, rendered with different props.</BodyText>
    <StudentCard name="Aarav Sharma" rollNo="24CS018" course="Computer Science" year="Year 2" />
    <StudentCard name="Meera Patel" rollNo="24CS027" course="Information Technology" year="Year 2" />
  </Page>;
}

