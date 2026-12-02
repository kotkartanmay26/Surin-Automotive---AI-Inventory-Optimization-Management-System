import React, { useMemo, useState } from 'react';
import { ScrollView, Text, TextInput, View } from 'react-native';
import { Card, Page, BodyText, Label, colors } from '../src/ui';

const courses = [
  { code: 'CS201', name: 'Data Structures', room: 'Lab 2', seats: 34 },
  { code: 'CS204', name: 'Mobile App Development', room: 'Lab 1', seats: 28 },
  { code: 'CS208', name: 'Database Systems', room: 'Room 14', seats: 31 },
  { code: 'CS212', name: 'Computer Networks', room: 'Room 08', seats: 26 },
  { code: 'CS216', name: 'Web Technologies', room: 'Lab 3', seats: 30 },
  { code: 'CS220', name: 'Software Engineering', room: 'Room 19', seats: 29 },
];

export default function Practical05({ onBack }) {
  const [query, setQuery] = useState('');
  const filtered = useMemo(() => courses.filter(course => `${course.code} ${course.name}`.toLowerCase().includes(query.toLowerCase())), [query]);
  return <Page number={5} title="Dynamic Course List" onBack={onBack}>
    <Card><Label>COURSE DIRECTORY</Label><BodyText>Search uses filter(); rows are rendered with map() inside a ScrollView.</BodyText>
      <TextInput value={query} onChangeText={setQuery} placeholder="Search courses" style={input} />
      <ScrollView style={{ maxHeight: 430 }} nestedScrollEnabled>
        {filtered.map(course => <View key={course.code} style={row}>
          <View style={codeBadge}><Text style={{ color: colors.blue, fontWeight: '900', fontSize: 11 }}>{course.code}</Text></View>
          <View style={{ flex: 1 }}><Text style={{ color: colors.ink, fontWeight: '800', fontSize: 13 }}>{course.name}</Text><Text style={{ color: colors.muted, fontSize: 11, marginTop: 3 }}>{course.room}  ·  {course.seats} students</Text></View>
          <Text style={{ color: colors.muted, fontSize: 19 }}>›</Text>
        </View>)}
        {!filtered.length ? <BodyText>No matching courses.</BodyText> : null}
      </ScrollView>
      <BodyText>{filtered.length} of {courses.length} courses</BodyText>
    </Card>
  </Page>;
}

const input = { height: 46, borderWidth: 1, borderColor: colors.line, borderRadius: 12, paddingHorizontal: 13, color: colors.ink, backgroundColor: '#FBFCFF' };
const row = { minHeight: 67, flexDirection: 'row', alignItems: 'center', gap: 11, borderBottomWidth: 1, borderColor: '#EEF1F6', paddingVertical: 10 };
const codeBadge = { backgroundColor: '#EEF3FF', borderRadius: 10, padding: 9 };

