import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Text, View } from 'react-native';
import { Card, Page, BodyText, Label, colors } from '../src/ui';

const Tab = createBottomTabNavigator();
function TabPanel({ icon, title, message }) {
  return <View style={{ flex: 1, backgroundColor: colors.bg, padding: 18, justifyContent: 'center' }}>
    <Card style={{ alignItems: 'center', paddingVertical: 25 }}><Text style={{ fontSize: 42 }}>{icon}</Text><Label>{title}</Label><BodyText style={{ textAlign: 'center' }}>{message}</BodyText></Card>
  </View>;
}

export default function Practical07({ onBack }) {
  return <Page number={7} title="Bottom Tab Navigation" onBack={onBack} scroll={false}>
    <Card><BodyText>Switch between Home, Courses and Profile using the bottom tabs.</BodyText></Card>
    <View style={{ flex: 1, minHeight: 390, overflow: 'hidden', borderRadius: 16 }}>
      <NavigationContainer>
        <Tab.Navigator screenOptions={{ headerShown: false, tabBarActiveTintColor: colors.blue, tabBarInactiveTintColor: colors.muted, tabBarStyle: { borderTopColor: colors.line, height: 62, paddingBottom: 8, paddingTop: 6 } }}>
          <Tab.Screen name="Home">{() => <TabPanel icon="🏠" title="Home tab" message="Welcome to the student dashboard." />}</Tab.Screen>
          <Tab.Screen name="Courses">{() => <TabPanel icon="📚" title="Courses tab" message="View your semester courses here." />}</Tab.Screen>
          <Tab.Screen name="Profile">{() => <TabPanel icon="👤" title="Profile tab" message="Your student profile is ready." />}</Tab.Screen>
        </Tab.Navigator>
      </NavigationContainer>
    </View>
  </Page>;
}

